"""Offline controls, provenance and recovery tests; no live provider permitted."""

import json
from pathlib import Path
import socket
import subprocess

import pytest

from multi_agent_personalities.application import individual_behavioral_evaluation as exp
from multi_agent_personalities.models.generation import GenerationMetadata, GenerationResult, TokenUsage
from multi_agent_personalities.models.persona import Persona
from multi_agent_personalities.models.model_selection import ModelSelection


@pytest.fixture(autouse=True)
def block_live(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("network/live provider forbidden in offline tests")
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    # Block SDK/CLI processes as well, while permitting provenance's local git reads.
    original = subprocess.Popen

    def local_git_only(args, *positional, **kwargs):
        if not isinstance(args, (list, tuple)) or args[0] != "git":
            forbidden()
        return original(args, *positional, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", local_git_only)
    from multi_agent_personalities.llm.copilot_provider import CopilotProvider
    monkeypatch.setattr(CopilotProvider, "__init__", forbidden)


class RecordingFactory:
    def __init__(self, fail_at=None, bad_metadata=False):
        self.instances = []
        self.requests = []
        self.fail_at = fail_at
        self.bad_metadata = bad_metadata

    def __call__(self, selection):
        owner = self

        class Provider:
            def generate(self, prompt, *, task_name):
                owner.requests.append((prompt, task_name, selection))
                if len(owner.requests) == owner.fail_at:
                    raise RuntimeError("synthetic technical failure")
                return GenerationResult(
                    text="I, Sherlock Holmes, suggest checking what remains uncertain. the_little_prince",
                    metadata=GenerationMetadata(
                        provider="wrong" if owner.bad_metadata else "copilot",
                        model="observed-model", model_selection=selection,
                        model_attribution="response", usage=TokenUsage(input_tokens=42, output_tokens=13),
                        request_id=f"offline-{len(owner.requests)}",
                    ),
                )

        provider = Provider()
        self.instances.append(provider)
        return provider


def test_exact_design_and_live_persona_binding():
    plan = exp.prepare()
    assert len(plan["trials"]) == len(set(plan["execution_order"])) == 12
    assert plan["execution_order"] == [f"T{i}_{slug}" for i in (1, 2, 3) for slug in exp.CHARACTERS]
    catalog = exp.load_character_catalog(exp.ROOT / "configs/characters.yaml")
    registry = {entry.slug: entry for entry in catalog.characters}
    for trial in plan["trials"]:
        entry = registry[trial["character_slug"]]
        assert exp.ROOT / trial["persona_source"] == entry.live_persona_path
        assert trial["persona_sha256"] == exp._digest(entry.live_persona_path.read_bytes())
        persona = Persona.model_validate_json(plan["sources"][trial["persona_source"]]["content"])
        assert persona.character_id == trial["character_id"] == entry.character_id
        assert persona.display_name in trial["resolved_prompt"]
        assert "## Conversation policy — dialogue_v3" in trial["resolved_prompt"]
        assert "No previous messages." in trial["resolved_prompt"]
        assert trial["prompt_sha256"] == exp._digest(trial["resolved_prompt"].encode())
    for topic in plan["config"]["topics"]:
        assert {t["topic"] for t in plan["trials"] if t["topic_id"] == topic["id"]} == {topic["text"]}
    assert plan["prompt_template_sha256"] == exp.prompt_template_sha256("dialogue_v3")
    assert exp._validate_plan(plan).model_selection == ModelSelection(
        mode="fusion", requested_model="fusion", fusion_tier="standard",
    )


def test_preflight_validates_identity(monkeypatch):
    catalog = exp.load_character_catalog(exp.ROOT / "configs/characters.yaml")
    first = catalog.characters[0].model_copy(update={
        "live_persona_path": exp.ROOT / "outputs/poirot/poirot_persona_generated.json",
    })
    monkeypatch.setattr(exp, "load_character_catalog", lambda _: catalog.model_copy(
        update={"characters": (first, *catalog.characters[1:])},
    ))
    with pytest.raises(ValueError, match="identity mismatch"):
        exp.prepare()


def test_all_trials_independent_and_metadata_preserved(tmp_path, monkeypatch):
    factory = RecordingFactory()
    calls = []
    original = exp.generate_reply

    def recording_runtime(**kwargs):
        calls.append(kwargs)
        assert kwargs["history"] == []
        assert kwargs["turn_index"] == 0
        assert kwargs["prompt_variant"] == "dialogue_v3"
        assert kwargs.get("scenario_context") is None
        assert kwargs.get("behavioral_profile") is None
        return original(**kwargs)

    monkeypatch.setattr(exp, "generate_reply", recording_runtime)
    output = tmp_path / "experiment"
    exp.execute(output, provider_factory=factory)
    assert len(calls) == len(factory.requests) == len(factory.instances) == 12
    assert len({id(p) for p in factory.instances}) == 12
    plan = exp._read(output / "plan.json")
    results = exp._results(output, plan)
    assert len(results) == 12
    for trial, (prompt, task_name, selection) in zip(plan["trials"], factory.requests, strict=True):
        assert prompt == trial["resolved_prompt"]
        assert task_name == trial["trial_id"]
        assert "suggest checking what remains uncertain" not in prompt
        result = results[trial["trial_id"]]
        assert result["started_at"] <= result["completed_at"]
        metadata = result["message"]["generation_metadata"]
        assert metadata["model"] == "observed-model"
        assert metadata["usage"] == {"input_tokens": 42, "output_tokens": 13}
        assert metadata["model_selection"] == selection.model_dump(mode="json")
    before = {p: p.read_bytes() for p in output.rglob("*.json")}
    for view in ("report", "review", "key", "status"):
        assert exp.inspect(output, view=view)
    assert {p: p.read_bytes() for p in output.rglob("*.json")} == before
    with pytest.raises(FileExistsError):
        exp.execute(output, provider_factory=factory)
    exp.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 12
    with pytest.raises(ValueError, match="incomplete"):
        exp.execute(output, resume=True, retry_trial="T1_sherlock", retry_reason="not allowed", provider_factory=factory)
    assert len(factory.requests) == 12


def test_failure_stops_and_resume_is_explicit(tmp_path):
    output = tmp_path / "experiment"
    factory = RecordingFactory(fail_at=3)
    with pytest.raises(RuntimeError, match="technical failure"):
        exp.execute(output, provider_factory=factory)
    assert len(factory.requests) == 3
    assert len(exp._results(output, exp._read(output / "plan.json"))) == 2
    trial_dir = output / "trials/T1_layton"
    failure = exp._read(trial_dir / "attempt_001/outcome.json")
    assert failure["status"] == "failed" and failure["request_count"] == 1
    assert "T1_layton: failed" in exp.inspect(output, view="status")
    assert "Completed: 2/12" in exp.inspect(output)
    with pytest.raises(ValueError, match="unresolved attempt"):
        exp.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 3
    with pytest.raises(ValueError, match="retry requires"):
        exp.execute(output, resume=True, retry_trial="T1_layton", provider_factory=factory)
    exp.execute(output, resume=True, retry_trial="T1_layton", retry_reason="inspected synthetic technical failure", provider_factory=factory)
    assert len(factory.requests) == 13
    assert len(exp._results(output, exp._read(output / "plan.json"))) == 12
    assert exp._read(trial_dir / "attempt_001/outcome.json") == failure
    assert exp._read(trial_dir / "attempt_002/started.json")["retry_reason"]
    assert exp._read(trial_dir / "result.json")["attempt_number"] == 2


def test_interrupted_request_not_silently_reissued(tmp_path):
    output = tmp_path / "experiment"
    factory = RecordingFactory(fail_at=1)
    with pytest.raises(RuntimeError):
        exp.execute(output, provider_factory=factory)
    # Model a crash after a request started but before outcome publication.
    (output / "trials/T1_sherlock/attempt_001/outcome.json").unlink()
    assert "interrupted/unknown" in exp.inspect(output, view="status")
    with pytest.raises(ValueError, match="unresolved attempt"):
        exp.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 1


def test_resume_between_trials_skips_completed_trial(tmp_path, monkeypatch):
    output = tmp_path / "experiment"
    factory = RecordingFactory()
    write = exp._write

    def interrupt_after_completion(path, payload):
        write(path, payload)
        if path.name == "outcome.json" and payload["status"] == "completed":
            raise KeyboardInterrupt("operator stopped between trials")

    monkeypatch.setattr(exp, "_write", interrupt_after_completion)
    with pytest.raises(KeyboardInterrupt):
        exp.execute(output, provider_factory=factory)
    assert len(factory.requests) == 1
    first_result = (output / "trials/T1_sherlock/result.json").read_bytes()
    monkeypatch.setattr(exp, "_write", write)
    exp.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 12
    assert (output / "trials/T1_sherlock/result.json").read_bytes() == first_result


def test_corrupt_failed_attempt_blocks_explicit_retry(tmp_path):
    output = tmp_path / "experiment"
    factory = RecordingFactory(fail_at=1)
    with pytest.raises(RuntimeError):
        exp.execute(output, provider_factory=factory)
    outcome = output / "trials/T1_sherlock/attempt_001/outcome.json"
    outcome.write_text(outcome.read_text().replace("synthetic technical failure", "changed failure"))
    with pytest.raises(ValueError, match="checksum mismatch"):
        exp.execute(output, resume=True, retry_trial="T1_sherlock", retry_reason="technical", provider_factory=factory)
    assert len(factory.requests) == 1


def test_prompt_guard_prevents_request_for_unrecorded_prompt():
    factory = RecordingFactory()
    selection = ModelSelection(mode="fusion", requested_model="fusion")
    guard = exp._ExactPromptProvider(factory(selection), "captured prompt")
    with pytest.raises(ValueError, match="runtime prompt differs"):
        guard.generate("different prompt", task_name="T1_sherlock")
    assert not factory.requests


def test_returned_response_preserved_on_validation_failure(tmp_path):
    output = tmp_path / "experiment"
    factory = RecordingFactory(bad_metadata=True)
    with pytest.raises(ValueError, match="metadata provider"):
        exp.execute(output, provider_factory=factory)
    failure = exp._read(output / "trials/T1_sherlock/attempt_001/outcome.json")
    assert failure["returned_result"]["text"].startswith("I, Sherlock Holmes")
    assert len(factory.requests) == 1


def test_corruption_and_drift_block_provider_requests(tmp_path, monkeypatch):
    output = tmp_path / "experiment"
    factory = RecordingFactory()
    exp.execute(output, provider_factory=factory)
    original_prepare = exp.prepare

    def drifted_prepare(**kwargs):
        plan = original_prepare(**kwargs)
        plan["git_revision"] = "different-revision"
        return plan

    monkeypatch.setattr(exp, "prepare", drifted_prepare)
    with pytest.raises(ValueError, match="input drift"):
        exp.execute(output, resume=True, provider_factory=factory)
    assert len(factory.requests) == 12
    result_path = output / "trials/T1_sherlock/result.json"
    wrapper = json.loads(result_path.read_text())
    wrapper["payload"]["message"]["text"] = "corrupted"
    result_path.write_text(json.dumps(wrapper))
    with pytest.raises(ValueError, match="checksum mismatch"):
        exp.inspect(output)
    plan_path = output / "plan.json"
    plan_path.write_text(plan_path.read_text().replace("historical letter", "changed letter"))
    with pytest.raises(ValueError, match="checksum mismatch"):
        exp.inspect(output)


def test_atomic_exclusive_writes_and_lock(tmp_path):
    path = tmp_path / "record.json"
    exp._write(path, {"value": 1})
    with pytest.raises(FileExistsError):
        exp._write(path, {"value": 2})
    assert exp._read(path) == {"value": 1}
    assert not list(tmp_path.glob("*.tmp"))
    with exp._lock(tmp_path):
        with pytest.raises(ValueError, match="another execution"):
            with exp._lock(tmp_path):
                pytest.fail("lock bypassed")


def test_dry_run_and_inspect_cli_are_offline(tmp_path, capsys, monkeypatch):
    output = tmp_path / "experiment"
    assert exp.main(["dry-run", "--output", str(output)]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["provider_requests"] == 0 and data["trial_count"] == 12
    assert not output.exists()
    with pytest.raises(SystemExit) as missing_live:
        exp.main(["generate", "--output", str(output)])
    assert missing_live.value.code == 2
    assert not output.exists()
    exp.execute(output, provider_factory=RecordingFactory())
    # Saved-report inspection must not even reload current inputs or provenance.
    monkeypatch.setattr(exp, "prepare", lambda **kwargs: pytest.fail("preflight during inspection"))
    for view in ("report", "review", "key", "status"):
        assert exp.main(["inspect", "--output", str(output), "--view", view]) == 0
        capsys.readouterr()


def test_review_redacts_identity_without_changing_canonical(tmp_path):
    output = tmp_path / "experiment"
    exp.execute(output, provider_factory=RecordingFactory())
    canonical = exp.inspect(output)
    review = exp.inspect(output, view="review")
    key = exp.inspect(output, view="key")
    assert "Sherlock Holmes" in canonical
    assert "Sherlock" not in review and "the_little_prince" not in review
    assert "[identity removed]" in review
    assert "I, [identity removed], suggest" in review
    assert "not style neutralization" in review
    assert "T1_sherlock" in key and "Sherlock Holmes" in key
    assert exp.inspect(output) == canonical
    for topic in ("T1", "T2", "T3"):
        for index in range(1, 5):
            assert f"### {topic}-R{index}" in review
            assert f"- {topic}-R{index}:" in key


@pytest.mark.parametrize("field,value", [
    ("history", ["peer"]), ("characters", ["sherlock", "poirot"]),
    ("prompt_variant", "baseline_v1"), ("trait_amplification", "on"),
    ("model_selection", {"mode": "fusion", "requested_model": "fusion", "fusion_tier": "high"}),
])
def test_design_changes_fail_validation(field, value):
    config = exp.prepare()["config"]
    config[field] = value
    with pytest.raises(ValueError):
        exp.Experiment.model_validate(config)
