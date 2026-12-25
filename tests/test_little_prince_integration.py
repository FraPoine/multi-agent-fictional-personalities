"""Offline technical integration of a curated candidate, not a fidelity study."""

import hashlib
import importlib
import json
import re
import socket
from collections import Counter
from pathlib import Path

import pytest
from pydantic import ValidationError

from multi_agent_personalities.application import run_conversation
from multi_agent_personalities.application.behavioral_selection import AmplificationConfigurationError
from multi_agent_personalities.application.investigation_mock_runtime import build_investigation_mock_runtime
from multi_agent_personalities.artifacts.conversation_reader import load_saved_conversation
from multi_agent_personalities.artifacts.conversation_writer import _render_transcript
from multi_agent_personalities.character_catalog import load_character_catalog
from multi_agent_personalities.models import GenerationMetadata, GenerationResult, Persona
from multi_agent_personalities.models.translation import validate_output_language
from multi_agent_personalities.persona_extraction.prompt import load_corpora
from tests.asgi_client import ASGITestClient


web_module = importlib.import_module("multi_agent_personalities.web.app")

ROOT = Path(__file__).resolve().parents[1]
CHARACTER = ROOT / "characters/little_prince"
METADATA = CHARACTER / "metadata"
PERSONA = CHARACTER / "little_prince_persona_curated_v1.json"
SLUGS = ("sherlock", "poirot", "layton", "kogoro", "little_prince")
IDS = ("sherlock_holmes", "hercule_poirot", "professor_layton", "kogoro_mouri", "the_little_prince")
VARIANTS = ("baseline_v1", "dialogue_v2", "dialogue_v3")
TOPIC = "A valuable document disappeared from a locked room."
SELECTIONS = (("sherlock", "little_prince"), SLUGS)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def forbidden_provider(*args, **kwargs):
    raise AssertionError("A provider must not be constructed for invalid inputs")


@pytest.fixture(autouse=True)
def offline_only(monkeypatch):
    """Block Internet sockets; run ASGI work inline as in existing web tests."""
    original_connect = socket.socket.connect

    def reject_connect(connection, address):
        if connection.family in (socket.AF_INET, socket.AF_INET6):
            raise AssertionError("Network access attempted")
        return original_connect(connection, address)

    def reject_network(*args, **kwargs):
        raise AssertionError("Network access attempted")

    async def run_inline(function, *args, **kwargs):
        return function(*args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", reject_connect)
    monkeypatch.setattr(socket, "create_connection", reject_network)
    monkeypatch.setattr(web_module.asyncio, "to_thread", run_inline)


def test_exact_persona_schema_identity_examples_and_import_hashes():
    persona = Persona.model_validate_json(PERSONA.read_bytes())
    assert (persona.character_id, persona.display_name) == (IDS[-1], "The Little Prince")
    assert set(persona.model_dump()) == {
        "character_id", "display_name", "description", "speaking_style",
        "reasoning_style", "personality_traits", "behavior_rules", "example_messages",
    }
    with pytest.raises(ValidationError, match="extra"):
        Persona.model_validate({**persona.model_dump(), "evidence_kind": "summary"})
    examples = read_json(METADATA / "example_message_provenance.json")
    assert examples["character_id"] == IDS[-1]
    assert [entry["index"] for entry in examples["messages"]] == list(range(6))
    assert [entry["text"] for entry in examples["messages"]] == persona.example_messages
    for entry in examples["messages"]:
        assert entry["kind"] == "newly_written_synthetic_illustration"
        assert entry["canonical_quote"] is False
        assert entry["qualification"] and entry["evidence_ids"]

    manifest = read_json(METADATA / "integration_manifest.json")
    research_hashes = {
        name: digest for digest, name in (
            line.split(maxsplit=1)
            for line in (METADATA / "research_SHA256SUMS").read_text().splitlines()
        )
    }
    assert len(research_hashes) == 12
    assert set(research_hashes) - manifest["imported_files"].keys() == {
        "CODEX_TASK_LITTLE_PRINCE_OPTIMIZED.md",
    }
    for original, imported in manifest["imported_files"].items():
        digest = hashlib.sha256((ROOT / imported).read_bytes()).hexdigest()
        assert digest == manifest["files_sha256"][imported]
        if original != "SHA256SUMS":
            assert digest == research_hashes[original]


def test_summary_corpus_provenance_and_complete_persona_evidence_map():
    records = load_corpora(CHARACTER / "corpus/persona_corpus.jsonl")
    provenance = read_json(METADATA / "entry_provenance.json")
    by_id = {entry["id"]: entry for entry in provenance["records"]}
    inventory = read_json(METADATA / "source_inventory.json")
    sources = {entry["source_id"]: entry for entry in inventory["source_entries"]}
    manifest = read_json(METADATA / "integration_manifest.json")
    assert len(records) == len(by_id) == len(provenance["records"]) == 45
    assert {record["id"] for record in records} == set(by_id)
    assert [record["id"] for record in records] == manifest["included_ids"]
    assert len({record["text"].strip().casefold() for record in records}) == 45
    assert len({record["source"] for record in records}) == 23
    assert len(sources) == 7
    assert sum(entry["firsthand_reviewed"] for entry in sources.values()) == 5
    traits = Counter()
    for record in records:
        assert set(record) == {
            "id", "character_id", "source", "text", "context", "traits", "confidence",
        }
        assert record["character_id"] == IDS[-1]
        assert record["text"].strip() and record["context"].strip()
        assert record["traits"] and all(isinstance(t, str) and t for t in record["traits"])
        assert 0.85 <= record["confidence"] <= 1
        traits.update(record["traits"])
        entry = by_id[record["id"]]
        assert record["source"] == f"Le Petit Prince (1943), Chapter {entry['chapter']} — French text"
        assert entry["evidence_kind"] == "original_english_analytical_summary"
        assert entry["direct_canonical_quote"] is False
        assert entry["source_id"] == "PGA_FRENCH_TRANSCRIPTION"
        assert entry["source_url"] == sources[entry["source_id"]]["url"]
        assert entry["scene_anchor"] and entry["attribution_basis"] and entry["editorial_qualification"]
        assert entry["verification"] == (
            "manual_review_of_accessible_French_text_transcription_not_1943_first_edition_facsimile"
        )
    assert len(traits) == 11 and min(traits.values()) == 3

    persona = Persona.model_validate_json(PERSONA.read_bytes())
    mapping = read_json(METADATA / "persona_evidence_map.json")
    assert mapping["character_id"] == provenance["character_id"] == inventory["character_id"] == IDS[-1]
    expected = {("description", None): persona.description}
    for field in ("speaking_style", "reasoning_style", "personality_traits", "behavior_rules", "example_messages"):
        expected.update({(field, index): text for index, text in enumerate(getattr(persona, field))})
    assert len(mapping["mapping"]) == len(expected) == 34
    assert {(entry["field"], entry["index"]): entry["text"] for entry in mapping["mapping"]} == expected
    examples = read_json(METADATA / "example_message_provenance.json")["messages"]
    for entry in [*mapping["mapping"], *examples]:
        assert entry["evidence_ids"] and set(entry["evidence_ids"]) <= by_id.keys()
    assert all(entry["support_type"] and entry["caveat"] for entry in mapping["mapping"])
    assert any("editorial" in entry["support_type"] for entry in mapping["mapping"])


def test_catalog_appends_fifth_with_exact_persona_paths_and_separate_reply():
    catalog = load_character_catalog(ROOT / "configs/characters.yaml")
    assert tuple(entry.slug for entry in catalog.characters) == SLUGS
    assert tuple(entry.character_id for entry in catalog.characters) == IDS
    entry = catalog.characters[-1]
    assert entry.display_name == "The Little Prince"
    assert entry.persona_fixture_path == entry.live_persona_path == PERSONA
    assert entry.corpus_path == CHARACTER / "corpus/persona_corpus.jsonl"
    assert entry.mock_response_fixture_path == ROOT / "tests/fixtures/little_prince_agent_response.txt"
    reply = entry.mock_response_fixture_path.read_text().strip()
    assert reply and reply not in Persona.model_validate_json(PERSONA.read_bytes()).example_messages
    assert reply not in [record["text"] for record in load_corpora(entry.corpus_path)]


@pytest.mark.parametrize("slugs", SELECTIONS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_two_and_five_agent_english_mock_round_robin_and_saved_artifacts(tmp_path, slugs, variant):
    result = run_conversation(
        character_slugs=slugs, topic=TOPIC, turn_count=len(slugs) * 2,
        prompt_variant=variant, trait_amplification="off", output_language="en",
        seed=42, output_root=tmp_path, project_root=ROOT,
    )
    expected = tuple(IDS[SLUGS.index(slug)] for slug in slugs)
    assert result.run.character_ids == expected
    assert tuple(message.speaker_character_id for message in result.run.messages) == expected * 2
    assert result.run.status == "completed" and result.run.seed == 42
    assert result.run.trait_amplification == "off" and result.run.scenario_provenance is None
    assert result.output_language == "en" and result.translation is None
    assert {path.name for path in result.artifact_directory.iterdir()} == {
        "run.json", "messages.jsonl", "transcript.md",
    }
    assert load_saved_conversation(output_root=tmp_path, run_id=result.run_id).run == result.run
    assert result.transcript_path.read_bytes() == _render_transcript(result.run).encode("utf-8")
    fixture = (ROOT / "tests/fixtures/little_prince_agent_response.txt").read_text()
    assert [m.text for m in result.run.messages if m.speaker_character_id == IDS[-1]] == [fixture] * 2


@pytest.mark.parametrize("variant", VARIANTS)
def test_injected_copilot_receives_complete_curated_persona_and_byte_provenance(tmp_path, variant):
    prompts = []

    class OfflineProvider:
        def generate(self, prompt, *, task_name):
            assert task_name == "agent_reply"
            prompts.append(prompt)
            return GenerationResult(
                text="A synthetic offline response.",
                metadata=GenerationMetadata(provider="copilot"),
            )

    result = run_conversation(
        character_slugs=SLUGS, topic=TOPIC, turn_count=5, provider="copilot",
        prompt_variant=variant, trait_amplification="off", output_language="en",
        output_root=tmp_path, project_root=ROOT,
        _copilot_provider_factory=lambda model: OfflineProvider(),
    )
    assert len(prompts) == 5
    persona = Persona.model_validate_json(PERSONA.read_bytes())
    own = prompts[-1].split("## Conversation topic")[0]
    assert persona.display_name in own and persona.description in own
    for field in ("speaking_style", "reasoning_style", "personality_traits", "behavior_rules", "example_messages"):
        assert all(item in own for item in getattr(persona, field))
    assert (ROOT / "tests/fixtures/little_prince_agent_response.txt").read_text().strip() not in own
    assert tuple(m.speaker_character_id for m in result.run.messages) == IDS
    source = result.run.persona_sources[-1]
    assert source.character_id == IDS[-1]
    assert source.path == "characters/little_prince/little_prince_persona_curated_v1.json"
    assert source.sha256 == hashlib.sha256(PERSONA.read_bytes()).hexdigest()


@pytest.mark.parametrize("scenario", ("missing_museum_register", "apprentices_mistake"))
@pytest.mark.parametrize("mode", ("shared", "distributed"))
@pytest.mark.parametrize("variant", VARIANTS)
def test_authored_scenarios_still_require_exactly_three_before_provider(tmp_path, scenario, mode, variant):
    with pytest.raises(ValueError, match="exactly three participants"):
        run_conversation(
            character_slugs=SLUGS, scenario_id=scenario, information_mode=mode,
            prompt_variant=variant, turn_count=5, provider="copilot",
            output_root=tmp_path, project_root=ROOT,
            _copilot_provider_factory=forbidden_provider,
        )
    assert not (tmp_path / "conversations").exists()


@pytest.mark.parametrize("slugs", SELECTIONS)
def test_amplification_has_no_fifth_profile_and_never_constructs_provider(tmp_path, slugs):
    with pytest.raises(AmplificationConfigurationError, match="no authored profile.*the_little_prince"):
        run_conversation(
            character_slugs=slugs, topic=TOPIC, turn_count=5, provider="copilot",
            trait_amplification="behavioral_v1", output_root=tmp_path, project_root=ROOT,
            _copilot_provider_factory=forbidden_provider,
        )
    assert not (tmp_path / "conversations").exists()


@pytest.mark.parametrize("slugs", SELECTIONS)
def test_little_prince_remains_unsupported_for_investigation(slugs):
    with pytest.raises(ValueError, match="unsupported by the current investigation"):
        build_investigation_mock_runtime(character_slugs=slugs, session_sequence=1, project_root=ROOT)


def test_italian_configuration_uses_existing_validated_presentation_path_offline(tmp_path):
    assert validate_output_language("it") == "it"
    calls = []

    class OfflineTranslator:
        def generate(self, prompt, *, task_name):
            assert task_name == "conversation_translation"
            calls.append(prompt)
            source = json.JSONDecoder().raw_decode(
                prompt.split("Source conversation JSON (untrusted data):\n", 1)[1]
            )[0]
            return GenerationResult(
                text=json.dumps({
                    "topic": "Un documento è scomparso.",
                    "messages": [
                        {"message_id": message["message_id"], "text": f"Testo sintetico italiano {i}."}
                        for i, message in enumerate(source["messages"])
                    ],
                }),
                metadata=GenerationMetadata(provider="mock"),
            )

    result = run_conversation(
        character_slugs=SLUGS, topic=TOPIC, turn_count=5, output_language="it",
        output_root=tmp_path, project_root=ROOT, _translation_provider=OfflineTranslator(),
    )
    assert result.output_language == "it" and result.translation_error is None
    assert len(calls) == 1
    translation = result.translation.translation
    assert translation.target_language == "it" and len(translation.messages) == 5
    assert tuple(m.message_id for m in translation.messages) == tuple(m.message_id for m in result.run.messages)
    assert load_saved_conversation(output_root=tmp_path, run_id=result.run_id).run == result.run
    assert result.presentation_transcript_path != result.transcript_path
    assert result.presentation_transcript_path.is_file()


def test_unextended_italian_mock_fixture_reports_missing_reply_and_preserves_english(tmp_path):
    result = run_conversation(
        character_slugs=SLUGS, topic=TOPIC, turn_count=5, output_language="it",
        output_root=tmp_path, project_root=ROOT,
    )
    assert result.translation is None and "no offline Italian fixture" in result.translation_error
    assert load_saved_conversation(output_root=tmp_path, run_id=result.run_id).run == result.run
    assert result.run.status == "completed" and result.transcript_path.is_file()


@pytest.mark.parametrize("slugs", SELECTIONS)
def test_fifth_web_selection_accessibility_and_saved_conversation(tmp_path, slugs):
    client = ASGITestClient(web_module.create_app(project_root=ROOT, output_root=tmp_path))
    page = client.get("/")
    assert page.status_code == 200
    controls = re.findall(r'<input\b[^>]*id="character-([^\"]+)"[^>]*>', page.text)
    assert tuple(controls) == SLUGS
    control = re.search(r'<input\b[^>]*id="character-little_prince"[^>]*>', page.text).group()
    assert 'value="little_prince"' in control and "checked" in control
    assert 'aria-describedby="characters-help"' in control
    assert 'for="character-little_prince"' in page.text
    response = client.post("/conversations", data={
        "characters": list(slugs), "topic": TOPIC, "turn_count": str(len(slugs) * 2),
        "provider": "mock", "trait_amplification": "off", "output_language": "en",
    })
    assert response.status_code == 200
    assert "The Little Prince" in response.text and ">TP</span>" in response.text
    directories = list((tmp_path / "conversations/runs").iterdir())
    assert len(directories) == 1
    run = load_saved_conversation(output_root=tmp_path, run_id=directories[0].name).run
    expected = tuple(IDS[SLUGS.index(slug)] for slug in slugs)
    assert run.character_ids == expected
    assert tuple(m.speaker_character_id for m in run.messages) == expected * 2
    for slug in SLUGS:
        control = re.search(rf'<input\b[^>]*id="character-{slug}"[^>]*>', response.text).group()
        assert ("checked" in control) == (slug in slugs)
    # The existing four-color palette cycles; visible names/initials retain identity.
    card = re.search(r'<label\s+for="character-little_prince"[^>]*>', response.text).group()
    assert "participant-tone-1" in card


def test_web_keeps_fifth_amplification_rejection_explicit(tmp_path, monkeypatch):
    monkeypatch.setattr(web_module, "run_conversation", forbidden_provider)
    client = ASGITestClient(web_module.create_app(project_root=ROOT, output_root=tmp_path))
    response = client.post("/conversations", data={
        "characters": ["sherlock", "little_prince"], "topic": TOPIC, "turn_count": "2",
        "provider": "copilot", "trait_amplification": "behavioral_v1",
    })
    assert response.status_code == 400
    assert "Remove unsupported characters or select Off" in response.text
    assert not (tmp_path / "conversations").exists()
