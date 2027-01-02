"""Small isolated, auditable individual-response experiment (no judge calls)."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import re
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import Callable, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
import yaml

from multi_agent_personalities.agent_runtime.runtime import _build_reply_prompt, generate_reply
from multi_agent_personalities.character_catalog import load_character_catalog
from multi_agent_personalities.llm.base import LLMProvider
from multi_agent_personalities.models.message import Message
from multi_agent_personalities.models.model_selection import ModelSelection
from multi_agent_personalities.models.persona import Persona
from multi_agent_personalities.prompt_variants import PROMPT_SOURCES, prompt_template_sha256

ROOT = Path(__file__).resolve().parents[3]
CONFIG = Path("configs/evaluation/individual_behavioral_v1.yaml")
OUTPUT = Path("outputs/evaluation/individual_behavioral_v1")
CHARACTERS = ("sherlock", "poirot", "layton", "little_prince")
# Fingerprint and capture the runtime implementation as well as input templates.
IMPLEMENTATION = (
    "application/individual_behavioral_evaluation.py", "agent_runtime/runtime.py",
    "agent_runtime/system_prompt.py", "character_catalog.py", "prompt_variants.py",
    "llm/copilot_provider.py", "llm/base.py", "models/persona.py",
    "models/model_selection.py", "models/generation.py", "models/message.py",
)


class Topic(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: Literal["T1", "T2", "T3"]
    title: str = Field(min_length=1)
    origin: Literal["new_development_probe", "repeated_library_discussion"]
    text: str = Field(min_length=1)


class Experiment(BaseModel):
    """Lock this version's design; altered conditions need a new experiment."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    experiment_id: Literal["individual_behavioral_v1"]
    characters: tuple[str, ...]
    prompt_variant: Literal["dialogue_v3"]
    provider: Literal["copilot"]
    model_selection: ModelSelection
    trait_amplification: Literal["off"]
    output_language: Literal["en"]
    history: tuple = ()
    turn_index: Literal[0]
    scenario_information_policy: None
    behavioral_extension: None
    memory_retrieval: Literal[False]
    character_specific_objectives: Literal[False]
    automatic_judge: Literal[False]
    shared_instructions: Literal[""]
    topics: tuple[Topic, ...]

    @model_validator(mode="after")
    def fixed_design(self):
        if self.characters != CHARACTERS or tuple(t.id for t in self.topics) != ("T1", "T2", "T3"):
            raise ValueError("v1 requires four ordered characters and three ordered topics")
        if self.history or self.model_selection != ModelSelection(
            mode="fusion", requested_model="fusion", fusion_tier="standard",
        ):
            raise ValueError("v1 requires empty history and Fusion Standard")
        if [t.origin for t in self.topics] != [
            "new_development_probe", "repeated_library_discussion", "new_development_probe",
        ]:
            raise ValueError("v1 topic origins must distinguish T2 from T1/T3")
        return self


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def _encoded(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _write(path: Path, payload) -> None:
    """Atomic, exclusive publication: even a crash cannot expose partial JSON."""
    data = _encoded({"sha256": _digest(_encoded(payload)), "payload": payload})
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
            # Hard-link publication is atomic and refuses an existing destination.
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def _read(path: Path):
    wrapper = json.loads(path.read_bytes())
    if wrapper["sha256"] != _digest(_encoded(wrapper["payload"])):
        raise ValueError(f"artifact checksum mismatch: {path}")
    return wrapper["payload"]


def prepare(*, project_root: Path = ROOT, config_path: Path | None = None) -> dict:
    """Offline preflight: resolve live personas and render all twelve prompts."""
    root = project_root.resolve()
    sources = {}

    def capture(path: Path) -> str:
        path = path.resolve()
        name = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        sources[name] = {"sha256": _digest(raw), "content": raw.decode("utf-8")}
        return name

    config_name = capture(config_path or root / CONFIG)
    config = Experiment.model_validate(yaml.safe_load(sources[config_name]["content"]))
    catalog_name = capture(root / "configs/characters.yaml")
    catalog = load_character_catalog(root / catalog_name)
    registry = {entry.slug: entry for entry in catalog.characters}
    for name in PROMPT_SOURCES[config.prompt_variant]:
        capture(root / "prompts" / name)
    for name in IMPLEMENTATION:
        capture(root / "src/multi_agent_personalities" / name)
    capture(root / "scripts/individual_behavioral_evaluation.py")
    capture(root / "docs/individual_behavioral_evaluation_protocol.md")
    personas = {}
    for slug in config.characters:
        entry = registry[slug]
        if entry.live_persona_path is None:
            raise ValueError(f"missing live persona: {slug}")
        name = capture(entry.live_persona_path)
        persona = Persona.model_validate_json(sources[name]["content"])
        if (persona.character_id, persona.display_name) != (entry.character_id, entry.display_name):
            raise ValueError(f"live persona identity mismatch: {slug}")
        personas[slug] = (name, persona)
    trials = []
    for topic in config.topics:
        for slug in config.characters:
            source, persona = personas[slug]
            prompt = _build_reply_prompt(
                persona=persona, topic=topic.text, history=[], prompt_variant=config.prompt_variant,
                _prompt_directory=root / "prompts",
            )
            trials.append({
                "trial_id": f"{topic.id}_{slug}", "order": len(trials) + 1,
                "character_slug": slug, "character_id": persona.character_id,
                "display_name": persona.display_name, "topic_id": topic.id,
                "topic": topic.text, "persona_source": source,
                "persona_sha256": sources[source]["sha256"],
                "resolved_prompt": prompt, "prompt_sha256": _digest(prompt.encode("utf-8")),
            })
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True)
    return {
        "schema_version": 1, "prepared_at": _now(), "git_revision": revision,
        "git_status": status, "config": config.model_dump(mode="json"),
        "prompt_template_sha256": prompt_template_sha256(config.prompt_variant, root / "prompts"),
        "sources": sources, "trials": trials,
        "execution_order": [trial["trial_id"] for trial in trials],
        "review_order_seed": 104729,
    }


def _validate_plan(plan: dict) -> Experiment:
    config = Experiment.model_validate(plan["config"])
    for name, source in plan["sources"].items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("unsafe source path")
        if source["sha256"] != _digest(source["content"].encode("utf-8")):
            raise ValueError(f"source checksum mismatch: {name}")
    expected = [f"{topic.id}_{slug}" for topic in config.topics for slug in config.characters]
    if [t["trial_id"] for t in plan["trials"]] != expected or plan["execution_order"] != expected:
        raise ValueError("invalid trial plan/order")
    for trial in plan["trials"]:
        if trial["prompt_sha256"] != _digest(trial["resolved_prompt"].encode("utf-8")):
            raise ValueError("prompt checksum mismatch")
        source = plan["sources"][trial["persona_source"]]
        persona = Persona.model_validate_json(source["content"])
        if (persona.character_id != trial["character_id"]
                or persona.display_name != trial["display_name"]
                or source["sha256"] != trial["persona_sha256"]):
            raise ValueError("persona binding mismatch")
    return config


def _default_provider(selection: ModelSelection) -> LLMProvider:
    # Import only on the explicit live path; dry-run/report never construct an SDK client.
    from multi_agent_personalities.llm.copilot_provider import CopilotProvider
    return CopilotProvider(selection_mode=selection.mode, fusion_tier=selection.fusion_tier)


class _ExactPromptProvider:
    """Guard the snapshot/runtime boundary and retain returned data on failure."""

    def __init__(self, provider: LLMProvider, prompt: str):
        self.provider, self.prompt = provider, prompt
        self.calls = 0
        self.result = None

    def generate(self, prompt: str, *, task_name: str):
        if self.calls or prompt != self.prompt:
            raise ValueError("runtime prompt differs from captured prompt or repeated request")
        self.calls += 1
        self.result = self.provider.generate(prompt, task_name=task_name)
        return self.result


@contextmanager
def _lock(output: Path):
    with (output / ".execution.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("another execution owns this output directory") from error
        yield


def _results(output: Path, plan: dict) -> dict:
    """Validate saved completions without loading current source inputs."""
    config = _validate_plan(plan)
    results = {}
    for trial in plan["trials"]:
        path = output / "trials" / trial["trial_id"] / "result.json"
        for attempt in path.parent.glob("attempt_*"):
            for name in ("started.json", "outcome.json"):
                record_path = attempt / name
                if record_path.exists():
                    record = _read(record_path)
                    if record["trial_id"] != trial["trial_id"]:
                        raise ValueError(f"attempt identity mismatch: {record_path}")
        if not path.exists():
            continue
        result = _read(path)
        message = Message.model_validate(result["message"])
        if (result["status"] != "completed" or result["trial_id"] != trial["trial_id"]
                or result["prompt_sha256"] != trial["prompt_sha256"]
                or message.run_id != trial["trial_id"] or message.turn_index != 0
                or message.speaker_character_id != trial["character_id"]
                or message.speaker_name != trial["display_name"] or message.error is not None
                or message.provider != config.provider or message.generation_metadata is None
                or message.generation_metadata.model_selection != config.model_selection):
            raise ValueError(f"invalid completed artifact: {path}")
        results[trial["trial_id"]] = result
    return results


def execute(
    output: Path = ROOT / OUTPUT, *, project_root: Path = ROOT, resume: bool = False,
    retry_trial: str | None = None, retry_reason: str | None = None,
    provider_factory: Callable[[ModelSelection], LLMProvider] = _default_provider,
) -> None:
    """Explicit generation; stop on first failure, never retry automatically."""
    if retry_trial and (not resume or not retry_reason or not retry_reason.strip()):
        raise ValueError("retry requires --resume and a nonempty --retry-reason")
    if retry_reason and not retry_trial:
        raise ValueError("retry reason requires --retry-trial")
    if not resume:
        plan = prepare(project_root=project_root)
        output.mkdir(parents=True, exist_ok=False)
        _write(output / "plan.json", plan)
    with _lock(output):
        plan = _read(output / "plan.json")
        config = _validate_plan(plan)
        # Resume is deliberately conservative: no source or revision drift.
        current = prepare(project_root=project_root)
        for key in ("git_revision", "sources", "config", "trials"):
            if current[key] != plan[key]:
                raise ValueError(f"resume input drift: {key}; restore captured sources/revision")
        completed = _results(output, plan)
        if retry_trial and (retry_trial not in plan["execution_order"] or retry_trial in completed):
            raise ValueError("retry trial must be a known, incomplete trial")
        # An interrupted/failed request is ambiguous. Explicit acknowledgement is required.
        for trial in plan["trials"]:
            trial_dir = output / "trials" / trial["trial_id"]
            if trial["trial_id"] not in completed and trial_dir.exists():
                attempts = list(trial_dir.glob("attempt_*"))
                if attempts and trial["trial_id"] != retry_trial:
                    raise ValueError(f"unresolved attempt: {trial['trial_id']}; inspect before explicit retry")
        with TemporaryDirectory(prefix="individual-behavioral-prompts-") as temporary:
            prompt_dir = Path(temporary)
            for name in PROMPT_SOURCES[config.prompt_variant]:
                target = prompt_dir / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(plan["sources"]["prompts/" + name]["content"].encode("utf-8"))
            for trial in plan["trials"]:
                if trial["trial_id"] in completed:
                    continue
                trial_dir = output / "trials" / trial["trial_id"]
                trial_dir.mkdir(parents=True, exist_ok=True)
                attempt_number = len(list(trial_dir.glob("attempt_*"))) + 1
                attempt = trial_dir / f"attempt_{attempt_number:03d}"
                attempt.mkdir()
                started = _now()
                _write(attempt / "started.json", {
                    "trial_id": trial["trial_id"], "started_at": started,
                    "planned_order": trial["order"], "attempt_number": attempt_number,
                    "git_revision": current["git_revision"], "git_status": current["git_status"],
                    "retry_reason": retry_reason if trial["trial_id"] == retry_trial else None,
                })
                guard = None
                try:
                    guard = _ExactPromptProvider(provider_factory(config.model_selection), trial["resolved_prompt"])
                    persona = Persona.model_validate_json(plan["sources"][trial["persona_source"]]["content"])
                    message = generate_reply(
                        persona=persona, history=[], topic=trial["topic"],
                        run_id=trial["trial_id"], turn_index=0,
                        provider=guard, provider_name=config.provider,
                        model_selection=config.model_selection, prompt_variant=config.prompt_variant,
                        task_name=trial["trial_id"], _prompt_directory=prompt_dir,
                    )
                    result = {
                        "trial_id": trial["trial_id"], "status": "completed",
                        "started_at": started, "completed_at": _now(),
                        "attempt_number": attempt_number, "prompt_sha256": trial["prompt_sha256"],
                        "message": message.model_dump(mode="json"),
                    }
                    _write(trial_dir / "result.json", result)
                    _write(attempt / "outcome.json", result)
                except BaseException as error:
                    # Even a returned response rejected by runtime validation is preserved.
                    if not (attempt / "outcome.json").exists():
                        _write(attempt / "outcome.json", {
                            "trial_id": trial["trial_id"], "status": "failed",
                            "started_at": started, "failed_at": _now(),
                            "error_type": type(error).__name__, "error": str(error),
                            "request_count": guard.calls if guard else 0,
                            "returned_result": guard.result.model_dump(mode="json")
                            if guard and guard.result is not None else None,
                        })
                    raise


def _redact(text: str, aliases: list[str]) -> str:
    # Names/tokens only: this does not neutralize style, catchphrases, or allusions.
    pattern = r"(?<!\w)(?:" + "|".join(re.escape(a) for a in sorted(set(aliases), key=len, reverse=True)) + r")(?!\w)"
    return re.sub(pattern, "[identity removed]", text, flags=re.IGNORECASE)


def inspect(output: Path = ROOT / OUTPUT, *, view: str = "report") -> str:
    """Read-only reports. Share only the review view with blind reviewers."""
    plan = _read(output / "plan.json")
    results = _results(output, plan)
    if view == "status":
        rows = []
        for trial in plan["trials"]:
            directory = output / "trials" / trial["trial_id"]
            state = "completed" if trial["trial_id"] in results else "pending"
            for attempt in sorted(directory.glob("attempt_*")):
                if state != "completed":
                    state = _read(attempt / "outcome.json")["status"] if (attempt / "outcome.json").exists() else "interrupted/unknown"
            rows.append(f"{trial['order']:02d} {trial['trial_id']}: {state}")
        return "\n".join(rows) + "\n"
    if view not in ("report", "review", "key"):
        raise ValueError("unknown inspection view")
    aliases = ["Sherlock Holmes", "Sherlock", "Holmes", "Hercule Poirot", "Hercule", "Poirot",
               "Professor Layton", "Hershel Layton", "Hershel", "Layton", "The Little Prince", "Little Prince"]
    aliases.extend(value for t in plan["trials"] for value in (t["character_id"], t["character_slug"], t["display_name"]))
    lines = ["# " + {"report": "Individual behavioral responses", "review": "Anonymous review", "key": "Private answer key"}[view], ""]
    if view != "key":
        lines += [f"Completed: {len(results)}/12. Pending responses are not generated by inspection.", ""]
    if view == "review":
        lines += ["Identity strings redacted; style and indirect disclosures may remain. This is not style neutralization.", ""]
    rng = random.Random(plan["review_order_seed"])
    for topic in plan["config"]["topics"]:
        lines += [f"## {topic['id']} — {topic['title']}", ""]
        if view != "key":
            lines += [topic["text"], ""]
        trials = [t for t in plan["trials"] if t["topic_id"] == topic["id"]]
        rng.shuffle(trials)
        for index, trial in enumerate(trials, 1):
            label = f"{topic['id']}-R{index}"
            result = results.get(trial["trial_id"])
            if view == "key":
                lines += [f"- {label}: {trial['trial_id']} — {trial['display_name']}"]
                continue
            lines += [f"### {label}" if view == "review" else f"### {trial['display_name']} ({trial['trial_id']})", ""]
            text = result["message"]["text"] if result else "[pending]"
            lines += [_redact(text, aliases) if view == "review" else text, ""]
            if view == "report" and result:
                metadata = result["message"]["generation_metadata"]
                lines += [f"Response model: {metadata['model']}; attribution: {metadata['model_attribution']}. "
                          f"Usage: {json.dumps(metadata['usage'])}.", ""]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dry-run", "generate", "inspect"))
    parser.add_argument("--output", type=Path, default=ROOT / OUTPUT)
    parser.add_argument("--live", action="store_true", help="explicitly enable Copilot requests")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--retry-trial")
    parser.add_argument("--retry-reason")
    parser.add_argument("--view", choices=("report", "review", "key", "status"), default="report")
    args = parser.parse_args(argv)
    if args.mode != "generate" and (args.live or args.resume or args.retry_trial or args.retry_reason):
        parser.error("execution flags require generate")
    try:
        if args.mode == "dry-run":
            plan = prepare()
            print(json.dumps({
                "git_revision": plan["git_revision"], "git_status": plan["git_status"],
                "trial_count": len(plan["trials"]), "execution_order": plan["execution_order"],
                "requested_configuration": plan["config"],
                "prompt_template_sha256": plan["prompt_template_sha256"],
                "personas": {t["character_slug"]: {"path": t["persona_source"], "sha256": t["persona_sha256"]} for t in plan["trials"]},
                "provider_requests": 0, "output_created": False,
            }, indent=2))
        elif args.mode == "inspect":
            print(inspect(args.output, view=args.view), end="")
        else:
            if not args.live:
                parser.error("generate requires --live; use dry-run for offline preflight")
            execute(args.output, resume=args.resume, retry_trial=args.retry_trial, retry_reason=args.retry_reason)
            print(inspect(args.output, view="status"), end="")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Stopped: {error}\nInspect saved status before resuming; no automatic retry.\n")
    return 0
