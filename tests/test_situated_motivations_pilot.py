"""Offline isolation, ownership, provenance, recovery and engine regression checks."""

import json
from pathlib import Path
import socket
import subprocess

import pytest
from pydantic import ValidationError

from multi_agent_personalities.application import situated_motivations_pilot as pilot
from multi_agent_personalities.models.generation import (
    GenerationMetadata, GenerationResult, TokenUsage, UsageEventProvenance,
)
from multi_agent_personalities.models.persona import Persona
from multi_agent_personalities.simulation.participant import ConversationParticipant
from multi_agent_personalities.simulation.engine import simulate_chat
from multi_agent_personalities.simulation.speaker_selector import RoundRobinSelector


@pytest.fixture(autouse=True)
def offline_only(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("live provider/network forbidden")
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    original = subprocess.Popen

    def git_only(command, *args, **kwargs):
        if not isinstance(command, (list, tuple)) or command[0] != "git":
            forbidden()
        return original(command, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", git_only)
    from multi_agent_personalities.llm.copilot_provider import CopilotProvider
    monkeypatch.setattr(CopilotProvider, "__init__", forbidden)


class RecordingFactory:
    def __init__(self, fail_at=None, interrupt_at=None, missing_at=None):
        self.requests = []
        self.results = []
        self.fail_at, self.interrupt_at, self.missing_at = fail_at, interrupt_at, missing_at

    def __call__(self, selection):
        owner = self

        class Provider:
            def generate(self, prompt, *, task_name):
                owner.requests.append((prompt, task_name, selection))
                index = len(owner.requests)
                if index == owner.fail_at:
                    raise RuntimeError("synthetic technical failure")
                if index == owner.interrupt_at:
                    raise KeyboardInterrupt("synthetic interruption")
                fingerprint = pilot._digest(prompt.encode())[:12]
                model = None if index == owner.missing_at else f"observed-{index % 2}"
                result = GenerationResult(text=f"Offline reply for input {fingerprint}.", metadata=GenerationMetadata(
                    provider="copilot", model=model, model_selection=selection,
                    model_attribution="missing" if model is None else "response",
                    usage=TokenUsage(input_tokens=len(prompt.split()), output_tokens=8),
                    request_id=f"offline-{fingerprint}",
                    usage_events=(UsageEventProvenance(model=model, input_tokens=len(prompt.split()), output_tokens=8),),
                ))
                owner.results.append(result)
                return result

        return Provider()


@pytest.fixture
def completed(tmp_path):
    factory = RecordingFactory(missing_at=3)
    output = tmp_path / "pilot"
    pilot.execute(output, provider_factory=factory)
    return output, factory


def test_exact_budget_matched_pairs_and_sources():
    plan = pilot.prepare()
    config = pilot._validate_plan(plan)
    assert plan["planned_conversations"] == len(plan["conversations"]) == 4
    assert plan["planned_turns"] == sum(len(c["turn_speakers"]) for c in plan["conversations"]) == 32
    assert [c["run_id"] for c in plan["conversations"]] == list(pilot.ORDER)
    for scenario in config.scenarios:
        pair = [c for c in plan["conversations"] if c["scenario_id"] == scenario.id]
        assert len(pair) == 2
        assert {k: v for k, v in pair[0].items() if k not in ("run_id", "condition")} == {
            k: v for k, v in pair[1].items() if k not in ("run_id", "condition")
        }
        assert pair[0]["turn_speakers"] == list(scenario.speaker_order) * 2
        for slug, motivation in scenario.motivations.items():
            assert 25 <= len(motivation.text.split()) <= 50
            binding = plan["personas"][slug]
            source = plan["sources"][binding["path"]]
            assert binding["sha256"] == pilot._digest(source["content"].encode())
            assert (pilot.ROOT / binding["path"]).read_bytes() == source["content"].encode()
            persona = Persona.model_validate_json(source["content"])
            assert persona.character_id == binding["character_id"]
            for reference in motivation.sources:
                assert getattr(persona, reference.field)[reference.index] == reference.quote
    assert config.scenarios[0].speaker_order[0] != config.scenarios[1].speaker_order[0]
    assert plan["base_template_sha256"] == pilot.prompt_template_sha256("dialogue_v3")


def test_exact_provider_inputs_ownership_metadata_and_history(completed):
    output, factory = completed
    plan, runs = pilot._load(output)
    config = pilot._validate_plan(plan)
    assert len(factory.requests) == len(factory.results) == sum(len(r.messages) for r in runs.values()) == 32
    position = 0
    for conversation in plan["conversations"]:
        run = runs[conversation["run_id"]]
        scenario = next(s for s in config.scenarios if s.id == conversation["scenario_id"])
        assert run.trait_amplification == "off" and run.scenario_provenance is None
        assert run.prompt_variant == "dialogue_v3" and run.seed == 42
        assert run.prompt_template_sha256 == plan["base_template_sha256"]
        for index, slug in enumerate(conversation["turn_speakers"]):
            saved = pilot._read(output / run.run_id / "turns" / f"{index:02d}" / "response.json")
            request = saved["request"]
            actual_prompt, task_name, selection = factory.requests[position]
            assert request["provider_prompt"] == actual_prompt
            assert request["complete_prompt_sha256"] == pilot._digest(actual_prompt.encode())
            assert request["base_prompt_sha256"] == pilot._digest(request["base_prompt"].encode())
            assert request["character_slug"] == slug and request["turn_index"] == index
            assert request["plan_sha256"] == pilot._digest(pilot._encoded(plan))
            assert request["condition"] == conversation["condition"]
            message = run.messages[index]
            assert message.speaker_character_id == plan["personas"][slug]["character_id"]
            assert message.generation_metadata == factory.results[position].metadata
            assert message.generation_metadata.model_selection == selection
            if conversation["condition"] == "A":
                assert actual_prompt == request["base_prompt"]
                assert request["motivation"] is None and request["motivation_template_sha256"] is None
                assert "## Situated motivation" not in actual_prompt
            else:
                assert actual_prompt.startswith(request["base_prompt"] + "\n")
                assert actual_prompt.count("## Situated motivation — v1") == 1
                assert scenario.motivations[slug].text in actual_prompt
                assert request["motivation_template_sha256"] == plan["motivation_template_sha256"]
                assert request["complete_prompt_sha256"] != request["base_prompt_sha256"]
                for other in set(pilot.CHARACTERS) - {slug}:
                    assert scenario.motivations[other].text not in actual_prompt
            for motivation in scenario.motivations.values():
                assert motivation.text not in request["base_prompt"]
            if index == 0:
                assert "No previous messages." in request["base_prompt"]
            else:
                for earlier in run.messages[:index]:
                    assert earlier.text in request["base_prompt"]
            for other_run in runs.values():
                if other_run.run_id != run.run_id:
                    assert other_run.messages[0].text not in request["base_prompt"]
            position += 1
        assert (output / run.run_id / "transcript.md").is_file()
    assert runs["S1-A"].unattributed_turn_count == 1
    assert runs["S1-A"].messages[2].model is None
    assert runs["S1-A"].model is None
    assert set(runs["S1-B"].observed_models) == {"observed-0", "observed-1"}
    for scenario in config.scenarios:
        a = pilot._read(output / f"{scenario.id}-A/turns/00/response.json")["request"]
        b = pilot._read(output / f"{scenario.id}-B/turns/00/response.json")["request"]
        assert a["base_prompt"] == b["base_prompt"]


def test_ordinary_engine_matches_condition_a(completed):
    output, _ = completed
    plan, runs = pilot._load(output)
    config = pilot._validate_plan(plan)
    conversation = plan["conversations"][0]
    factory = RecordingFactory(missing_at=3)
    participants = []
    for slug in conversation["speaker_order"]:
        source = plan["personas"][slug]["path"]
        participants.append(ConversationParticipant(
            persona=Persona.model_validate_json(plan["sources"][source]["content"]),
            provider=factory(config.model_selection), provider_name="copilot", model_selection=config.model_selection,
        ))
    ordinary = simulate_chat(participants=participants, speaker_selector=RoundRobinSelector(),
        topic=conversation["topic"], turn_count=8, seed=42, run_id="S1-A",
        timestamp=runs["S1-A"].created_at, prompt_variant="dialogue_v3")
    assert ordinary == runs["S1-A"]
    with pytest.raises(ValueError, match="standard reply generator"):
        simulate_chat(participants=participants, speaker_selector=RoundRobinSelector(), topic="test",
                      turn_count=8, seed=42, prompt_variant="dialogue_v3", turn_reply_generator=lambda **kwargs: None)


def test_no_calls_during_cli_preflight_or_saved_inspection(tmp_path, completed, monkeypatch, capsys):
    dry_output = tmp_path / "dry"
    assert pilot.main(["dry-run", "--output", str(dry_output)]) == 0
    preflight = json.loads(capsys.readouterr().out)
    assert preflight["provider_requests"] == 0 and preflight["planned_turns"] == 32
    assert not dry_output.exists()
    with pytest.raises(SystemExit) as missing_live:
        pilot.main(["generate", "--output", str(dry_output)])
    assert missing_live.value.code == 2 and not dry_output.exists()
    output, factory = completed
    before = {p: p.read_bytes() for p in output.rglob("*") if p.is_file()}
    monkeypatch.setattr(pilot, "prepare", lambda **kwargs: pytest.fail("current inputs accessed by inspection"))
    for view in ("status", "report"):
        assert pilot.main(["inspect", "--output", str(output), "--view", view]) == 0
        capsys.readouterr()
    assert {p: p.read_bytes() for p in output.rglob("*") if p.is_file()} == before
    assert len(factory.requests) == 32


def test_existing_output_and_completed_turns_never_regenerated(completed):
    output, factory = completed
    before = {p: p.read_bytes() for p in output.rglob("*") if p.is_file()}
    with pytest.raises(FileExistsError):
        pilot.execute(output, provider_factory=factory)
    pilot.execute(output, resume=True, provider_factory=factory)
    assert {p: p.read_bytes() for p in output.rglob("*") if p.is_file()} == before
    with pytest.raises(ValueError, match="no saved response"):
        pilot.execute(output, resume=True, retry_turn="S1-A:0", retry_reason="not allowed", provider_factory=factory)
    assert len(factory.requests) == 32


@pytest.mark.parametrize("interruption", [False, True])
def test_failure_preserved_and_successful_history_replayed(tmp_path, interruption):
    output = tmp_path / "pilot"
    factory = RecordingFactory(interrupt_at=3) if interruption else RecordingFactory(fail_at=3)
    error_type = KeyboardInterrupt if interruption else RuntimeError
    with pytest.raises(error_type):
        pilot.execute(output, provider_factory=factory)
    assert len(factory.requests) == 3
    assert not (output / "S1-A/result.json").exists()
    saved = (output / "S1-A/turns/00/response.json").read_bytes()
    request_path = output / "S1-A/turns/02/attempt_001/request.json"
    original_request = request_path.read_bytes()
    state = "interrupted" if interruption else "failed"
    assert pilot._read(output / "S1-A/turns/02/attempt_001/outcome.json")["status"] == state
    assert pilot._read(output / "S1-A/execution_001/outcome.json")["status"] == state
    assert state in pilot.inspect(output, view="status")
    with pytest.raises(ValueError, match="unresolved turn"):
        pilot.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 3
    with pytest.raises(ValueError, match="retry requires"):
        pilot.execute(output, resume=True, retry_turn="S1-A:2", provider_factory=factory)
    pilot.execute(output, resume=True, retry_turn="S1-A:2", retry_reason="inspected technical failure", provider_factory=factory)
    assert len(factory.requests) == 33
    assert len(pilot._load(output)[1]) == 4
    assert (output / "S1-A/turns/00/response.json").read_bytes() == saved
    assert request_path.read_bytes() == original_request
    assert pilot._read(output / "S1-A/turns/02/attempt_002/request.json")["retry_reason"]


def test_unknown_interruption_requires_explicit_retry(tmp_path):
    output = tmp_path / "pilot"
    factory = RecordingFactory(fail_at=1)
    with pytest.raises(RuntimeError):
        pilot.execute(output, provider_factory=factory)
    (output / "S1-A/turns/00/attempt_001/outcome.json").unlink()
    assert "interrupted/unknown" in pilot.inspect(output, view="status")
    with pytest.raises(ValueError, match="unresolved turn"):
        pilot.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 1


def test_response_saved_before_interruption_needs_no_retry(tmp_path, monkeypatch):
    output = tmp_path / "pilot"
    factory = RecordingFactory()
    write = pilot._write
    interrupted = False

    def stop_after_response(path, data):
        nonlocal interrupted
        write(path, data)
        if path.name == "response.json" and not interrupted:
            interrupted = True
            raise KeyboardInterrupt("after response publication")

    monkeypatch.setattr(pilot, "_write", stop_after_response)
    with pytest.raises(KeyboardInterrupt):
        pilot.execute(output, provider_factory=factory)
    assert len(factory.requests) == 1
    monkeypatch.setattr(pilot, "_write", write)
    pilot.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 32


def test_invalid_returned_metadata_is_preserved_and_never_retried(tmp_path):
    output = tmp_path / "pilot"
    factory = RecordingFactory()

    def invalid_factory(selection):
        provider = factory(selection)

        class InvalidProvider:
            def generate(self, prompt, *, task_name):
                result = provider.generate(prompt, task_name=task_name)
                return result.model_copy(update={
                    "metadata": result.metadata.model_copy(update={"provider": "unexpected"}),
                })

        return InvalidProvider()

    with pytest.raises(ValueError, match="provider"):
        pilot.execute(output, provider_factory=invalid_factory)
    saved_path = output / "S1-A/turns/00/response.json"
    original = saved_path.read_bytes()
    assert pilot._read(saved_path)["generation_result"]["metadata"]["provider"] == "unexpected"
    assert len(factory.requests) == 1
    with pytest.raises(ValueError, match="provider"):
        pilot.execute(output, resume=True, retry_turn="S1-A:0", retry_reason="cannot overwrite", provider_factory=factory)
    assert saved_path.read_bytes() == original
    assert len(factory.requests) == 1


def test_captured_plan_fingerprints_and_persona_bindings_are_validated():
    plan = pilot.prepare()
    plan["base_template_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="template fingerprint"):
        pilot._validate_plan(plan)
    plan = pilot.prepare()
    plan["personas"]["little_prince"]["character_id"] = "sherlock_holmes"
    with pytest.raises(ValueError, match="Persona binding"):
        pilot._validate_plan(plan)


def test_corruption_and_source_drift_stop_before_calls(completed, monkeypatch):
    output, factory = completed
    original_prepare = pilot.prepare

    def drifted_prepare(**kwargs):
        plan = original_prepare(**kwargs)
        plan["git_revision"] = "different-checkout"
        return plan

    monkeypatch.setattr(pilot, "prepare", drifted_prepare)
    with pytest.raises(ValueError, match="source/revision drift"):
        pilot.execute(output, resume=True, provider_factory=factory)
    path = output / "S1-A/turns/00/response.json"
    path.write_text(path.read_text().replace("Offline reply", "Changed reply"))
    with pytest.raises(ValueError, match="checksum mismatch"):
        pilot.inspect(output)
    assert len(factory.requests) == 32


def test_wrong_prompt_capture_detected_even_with_valid_envelope(completed):
    output, factory = completed
    path = output / "S1-B/turns/00/response.json"
    saved = pilot._read(path)
    saved["request"]["provider_prompt"] += "injected extra motivation"
    path.unlink()
    pilot._write(path, saved)
    with pytest.raises(ValueError, match="saved turn input mismatch"):
        pilot.inspect(output)
    assert len(factory.requests) == 32


def test_base_prompt_drift_blocks_generation(tmp_path, monkeypatch):
    factory = RecordingFactory()
    original = pilot._build_reply_prompt
    monkeypatch.setattr(pilot, "_build_reply_prompt", lambda **kwargs: original(**kwargs) + "changed base")
    with pytest.raises(ValueError, match="base prompt differs"):
        pilot.execute(tmp_path / "pilot", provider_factory=factory)
    assert not factory.requests


def test_template_does_not_evaluate_motivation_text():
    base = "BASE\n"
    motivation = "Literal {{ other_agent_motivation }} and {% include 'secret' %}"
    result = pilot.compose(base, condition="B", motivation=motivation, template="MOTIVATION: {{ motivation }}")
    assert motivation in result
    assert pilot.compose(base, condition="A", motivation=motivation, template="ignored") == base


@pytest.mark.parametrize("change", ["turns", "characters", "selection", "order", "ownership", "reference"])
def test_invalid_design_or_motivation_sources_fail_preflight(change, monkeypatch):
    original = pilot.yaml.safe_load

    def changed(source):
        data = original(source)
        if not isinstance(data, dict) or data.get("experiment_id") != "situated_motivations_v1":
            return data
        if change == "turns": data["turn_count"] = 9
        if change == "characters": data["characters"] = ["sherlock", "poirot"]
        if change == "selection": data["model_selection"]["fusion_tier"] = "high"
        if change == "order": data["scenarios"][1]["speaker_order"] = data["scenarios"][0]["speaker_order"]
        if change == "ownership": del data["scenarios"][0]["motivations"]["little_prince"]
        if change == "reference": data["scenarios"][0]["motivations"]["sherlock"]["sources"][0]["quote"] = "not in Persona"
        return data

    monkeypatch.setattr(pilot.yaml, "safe_load", changed)
    with pytest.raises((ValidationError, ValueError)):
        pilot.prepare()
