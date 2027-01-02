"""Experimental prompt adapter around the unchanged conversation engine."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import Callable, Literal

from jinja2 import Environment, StrictUndefined
from pydantic import BaseModel, ConfigDict, Field, model_validator
import yaml

from multi_agent_personalities.agent_runtime.runtime import _build_reply_prompt
from multi_agent_personalities.application.individual_behavioral_evaluation import (
    ROOT, CHARACTERS, _default_provider, _digest, _encoded, _lock, _now, _read, _write,
)
from multi_agent_personalities.artifacts.conversation_writer import _render_transcript
from multi_agent_personalities.character_catalog import load_character_catalog
from multi_agent_personalities.llm.base import LLMProvider
from multi_agent_personalities.models.conversation import ConversationRun
from multi_agent_personalities.models.generation import GenerationResult
from multi_agent_personalities.models.message import Message
from multi_agent_personalities.models.model_selection import ModelSelection
from multi_agent_personalities.models.persona import Persona
from multi_agent_personalities.models.scenario_run import PromptSource, source_sha256
from multi_agent_personalities.prompt_variants import PROMPT_SOURCES, prompt_template_sha256
from multi_agent_personalities.simulation.engine import simulate_chat
from multi_agent_personalities.simulation.participant import ConversationParticipant
from multi_agent_personalities.simulation.speaker_selector import RoundRobinSelector

CONFIG = Path("configs/evaluation/situated_motivations_v1.yaml")
OUTPUT = Path("outputs/evaluation/situated_motivations_v1")
TEMPLATE = "conversation/situated_motivation_v1.j2"
ORDER = ("S1-A", "S1-B", "S2-B", "S2-A")


class SourceReference(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    field: Literal["reasoning_style", "personality_traits", "behavior_rules"]
    index: int = Field(ge=0, strict=True)
    quote: str = Field(min_length=1)


class Motivation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: str
    sources: tuple[SourceReference, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def concise(self):
        if not 25 <= len(self.text.split()) <= 50:
            raise ValueError("motivation must contain 25–50 words")
        return self


class PilotScenario(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: Literal["S1", "S2"]
    title: str = Field(min_length=1)
    text: str = Field(min_length=1)
    speaker_order: tuple[str, ...]
    motivations: dict[str, Motivation]

    @model_validator(mode="after")
    def ownership(self):
        if (len(self.speaker_order) != 4 or set(self.speaker_order) != set(CHARACTERS)
                or set(self.motivations) != set(CHARACTERS)):
            raise ValueError("each scenario requires four unique speakers and their own motivations")
        return self


class PilotConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    experiment_id: Literal["situated_motivations_v1"]
    characters: tuple[str, ...]
    turn_count: Literal[8]
    seed: Literal[42]
    prompt_variant: Literal["dialogue_v3"]
    trait_amplification: Literal["off"]
    provider: Literal["copilot"]
    model_selection: ModelSelection
    output_language: Literal["en"]
    motivation_template: Literal["conversation/situated_motivation_v1.j2"]
    execution_order: tuple[str, ...]
    scenarios: tuple[PilotScenario, ...]

    @model_validator(mode="after")
    def design(self):
        if (self.characters != CHARACTERS or self.execution_order != ORDER
                or tuple(s.id for s in self.scenarios) != ("S1", "S2")):
            raise ValueError("v1 requires four characters, two scenarios and the prespecified execution order")
        if self.scenarios[0].speaker_order == self.scenarios[1].speaker_order:
            raise ValueError("scenarios require different speaker orders")
        if self.scenarios[0].speaker_order[0] == self.scenarios[1].speaker_order[0]:
            raise ValueError("scenarios require different opening speakers")
        if self.model_selection != ModelSelection(mode="fusion", requested_model="fusion", fusion_tier="standard"):
            raise ValueError("v1 requires Copilot Fusion Standard")
        return self


def compose(base: str, *, condition: str, motivation: str, template: str) -> str:
    """Append only the bound speaker's priority; do not compile runtime text."""
    if condition == "A":
        return base
    if condition != "B":
        raise ValueError("unknown condition")
    extension = Environment(undefined=StrictUndefined, autoescape=False).from_string(template).render(motivation=motivation)
    return base + "\n" + extension.strip() + "\n"


def prepare(*, project_root: Path = ROOT) -> dict:
    """Capture source inputs, validate Persona support and plan 32 turns offline."""
    root = project_root.resolve()
    sources = {}

    def capture(path: Path) -> str:
        name = path.resolve().relative_to(root).as_posix()
        raw = path.read_bytes()
        sources[name] = {"content": raw.decode("utf-8"), "sha256": _digest(raw)}
        return name

    name = capture(root / CONFIG)
    config = PilotConfig.model_validate(yaml.safe_load(sources[name]["content"]))
    capture(root / "configs/characters.yaml")
    catalog = load_character_catalog(root / "configs/characters.yaml")
    registry = {entry.slug: entry for entry in catalog.characters}
    bindings = {}
    for slug in config.characters:
        entry = registry[slug]
        if entry.live_persona_path is None:
            raise ValueError(f"missing live Persona: {slug}")
        path = capture(entry.live_persona_path)
        persona = Persona.model_validate_json(sources[path]["content"])
        if (persona.character_id, persona.display_name) != (entry.character_id, entry.display_name):
            raise ValueError(f"Persona identity mismatch: {slug}")
        for scenario in config.scenarios:
            for reference in scenario.motivations[slug].sources:
                values = getattr(persona, reference.field)
                if reference.index >= len(values) or values[reference.index] != reference.quote:
                    raise ValueError(f"motivation source mismatch: {scenario.id}/{slug}/{reference.field}[{reference.index}]")
        bindings[slug] = {"path": path, "sha256": sources[path]["sha256"],
                          "character_id": persona.character_id, "display_name": persona.display_name}
    for name in (*PROMPT_SOURCES[config.prompt_variant], TEMPLATE):
        capture(root / "prompts" / name)
    # Capture relevant implementation inputs without changing production code.
    for name in (
        "application/situated_motivations_pilot.py", "application/individual_behavioral_evaluation.py",
        "agent_runtime/runtime.py", "agent_runtime/system_prompt.py", "character_catalog.py",
        "prompt_variants.py", "simulation/engine.py", "simulation/participant.py",
        "simulation/speaker_selector.py", "llm/copilot_provider.py", "llm/base.py",
        "models/conversation.py", "models/message.py", "models/generation.py", "models/persona.py",
        "models/model_selection.py", "artifacts/conversation_writer.py",
        "models/scenario_run.py",
    ):
        capture(root / "src/multi_agent_personalities" / name)
    for name in ("scripts/situated_motivations_pilot.py", "requirements.txt",
                 "docs/situated_motivations_experimental_protocol.md"):
        capture(root / name)
    scenarios = {s.id: s for s in config.scenarios}
    conversations = []
    for run_id in config.execution_order:
        scenario_id, condition = run_id.split("-")
        scenario = scenarios[scenario_id]
        conversations.append({
            "run_id": run_id, "scenario_id": scenario_id, "condition": condition,
            "topic": scenario.text, "speaker_order": list(scenario.speaker_order),
            "turn_speakers": list(scenario.speaker_order) * 2,
        })
        # Exercise the existing renderer and the extension for every participant.
        for slug in scenario.speaker_order:
            persona = Persona.model_validate_json(sources[bindings[slug]["path"]]["content"])
            base = _build_reply_prompt(persona=persona, topic=scenario.text, history=[],
                                       prompt_variant=config.prompt_variant, _prompt_directory=root / "prompts")
            compose(base, condition=condition, motivation=scenario.motivations[slug].text,
                    template=sources["prompts/" + TEMPLATE]["content"])
    return {
        "schema_version": 1, "prepared_at": _now(),
        "git_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
        "git_status": subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True),
        "config": config.model_dump(mode="json"), "sources": sources, "personas": bindings,
        "base_template_sha256": prompt_template_sha256(config.prompt_variant, root / "prompts"),
        "motivation_template_sha256": sources["prompts/" + TEMPLATE]["sha256"],
        "conversations": conversations, "planned_conversations": 4, "planned_turns": 32,
    }


def _validate_plan(plan: dict) -> PilotConfig:
    config = PilotConfig.model_validate(plan["config"])
    for name, source in plan["sources"].items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("unsafe captured source path")
        if source["sha256"] != _digest(source["content"].encode("utf-8")):
            raise ValueError(f"source checksum mismatch: {name}")
    base_sources = tuple(PromptSource(path=name, content=plan["sources"]["prompts/" + name]["content"])
                         for name in PROMPT_SOURCES[config.prompt_variant])
    if source_sha256(base_sources) != plan["base_template_sha256"]:
        raise ValueError("base template fingerprint mismatch")
    if plan["sources"]["prompts/" + TEMPLATE]["sha256"] != plan["motivation_template_sha256"]:
        raise ValueError("motivation template fingerprint mismatch")
    captured_config = PilotConfig.model_validate(yaml.safe_load(plan["sources"][CONFIG.as_posix()]["content"]))
    if captured_config != config:
        raise ValueError("configuration differs from captured source")
    for slug in config.characters:
        binding = plan["personas"][slug]
        source = plan["sources"][binding["path"]]
        persona = Persona.model_validate_json(source["content"])
        if (binding["sha256"] != source["sha256"] or binding["character_id"] != persona.character_id
                or binding["display_name"] != persona.display_name):
            raise ValueError("captured Persona binding mismatch")
    if [c["run_id"] for c in plan["conversations"]] != list(config.execution_order):
        raise ValueError("conversation order mismatch")
    if plan["planned_conversations"] != 4 or plan["planned_turns"] != 32:
        raise ValueError("invalid planned budget")
    for conversation in plan["conversations"]:
        scenario_id, condition = conversation["run_id"].split("-")
        scenario = next(s for s in config.scenarios if s.id == scenario_id)
        if (conversation["scenario_id"] != scenario_id or conversation["condition"] != condition
                or conversation["topic"] != scenario.text
                or conversation["speaker_order"] != list(scenario.speaker_order)
                or conversation["turn_speakers"] != list(scenario.speaker_order) * 2):
            raise ValueError("conversation differs from the prespecified design")
    return config


def _message(result: GenerationResult, *, binding: dict, run_id: str, index: int, timestamp: str,
             config: PilotConfig) -> Message:
    if result.metadata.model_selection != config.model_selection:
        raise ValueError("returned model selection differs from the pilot")
    return Message(
        message_id=f"{run_id}_message_{index:04d}", run_id=run_id, turn_index=index,
        speaker_character_id=binding["character_id"], speaker_name=binding["display_name"],
        text=result.text, provider=config.provider, model=result.metadata.model,
        generation_metadata=result.metadata, timestamp=timestamp,
    )


class RecordingMotivationAdapter:
    """Speaker-bound adapter; delegates once or replays an immutable saved turn."""

    def __init__(self, state: _ConversationRecording, slug: str):
        self.state, self.slug = state, slug

    def generate(self, prompt: str, *, task_name: str) -> GenerationResult:
        return self.state.generate(self.slug, prompt, task_name=task_name)


class _ConversationRecording:
    def __init__(self, *, plan, conversation, directory, prompt_directory, timestamp,
                 provider_factory, retry_turn=None, retry_reason=None, readonly=False):
        self.plan, self.conversation, self.directory = plan, conversation, directory
        self.config = _validate_plan(plan)
        self.scenario = next(s for s in self.config.scenarios if s.id == conversation["scenario_id"])
        self.prompt_directory, self.timestamp = prompt_directory, timestamp
        self.provider_factory, self.retry_turn, self.retry_reason = provider_factory, retry_turn, retry_reason
        self.readonly = readonly
        self.history = []

    def generate(self, slug: str, base: str, *, task_name: str) -> GenerationResult:
        index = len(self.history)
        if index >= 8 or self.conversation["turn_speakers"][index] != slug:
            raise ValueError("adapter ownership or round-robin order mismatch")
        binding = self.plan["personas"][slug]
        persona = Persona.model_validate_json(self.plan["sources"][binding["path"]]["content"])
        expected = _build_reply_prompt(persona=persona, topic=self.conversation["topic"], history=self.history,
                                       prompt_variant=self.config.prompt_variant, _prompt_directory=self.prompt_directory)
        if base != expected:
            raise ValueError("engine base prompt differs from captured sources/history")
        condition = self.conversation["condition"]
        motivation = self.scenario.motivations[slug].text
        actual = compose(base, condition=condition, motivation=motivation,
                         template=self.plan["sources"]["prompts/" + TEMPLATE]["content"])
        request = {
            "conversation_id": self.conversation["run_id"], "condition": condition,
            "turn_index": index, "character_slug": slug, "character_id": binding["character_id"],
            "task_name": task_name, "base_prompt": base, "base_prompt_sha256": _digest(base.encode("utf-8")),
            "provider_prompt": actual, "complete_prompt_sha256": _digest(actual.encode("utf-8")),
            "base_template_sha256": self.plan["base_template_sha256"],
            "motivation_template_sha256": self.plan["motivation_template_sha256"] if condition == "B" else None,
            "motivation": motivation if condition == "B" else None,
            "plan_sha256": _digest(_encoded(self.plan)),
        }
        directory = self.directory / "turns" / f"{index:02d}"
        if not self.readonly:
            directory.mkdir(parents=True, exist_ok=True)
        response_path = directory / "response.json"
        if response_path.exists():
            saved = _read(response_path)
            if saved["request"] != request:
                raise ValueError("saved turn input mismatch; refusing replay or regeneration")
            result = GenerationResult.model_validate(saved["generation_result"])
        else:
            if self.readonly:
                raise ValueError("missing saved response during read-only validation")
            attempts = sorted(directory.glob("attempt_*"))
            turn_id = f"{self.conversation['run_id']}:{index}"
            if attempts and self.retry_turn != turn_id:
                raise ValueError(f"unresolved turn {turn_id}; inspect before explicit technical retry")
            attempt = directory / f"attempt_{len(attempts) + 1:03d}"
            attempt.mkdir()
            started = _now()
            _write(attempt / "request.json", {
                "request": request, "started_at": started,
                "retry_reason": self.retry_reason if attempts else None,
            })
            result = None
            try:
                result = self.provider_factory(self.config.model_selection).generate(actual, task_name=task_name)
                _write(response_path, {"request": request, "started_at": started, "returned_at": _now(),
                                       "attempt": attempt.name, "generation_result": result.model_dump(mode="json")})
                _write(attempt / "outcome.json", {"status": "returned", "returned_at": _now()})
            except BaseException as error:
                if not (attempt / "outcome.json").exists():
                    _write(attempt / "outcome.json", {
                        "status": "interrupted" if isinstance(error, (KeyboardInterrupt, SystemExit)) else "failed",
                        "stopped_at": _now(), "error_type": type(error).__name__, "error": str(error),
                        "returned_result": result.model_dump(mode="json") if result is not None else None,
                    })
                raise
        self.history.append(_message(result, binding=binding, run_id=self.conversation["run_id"],
                                     index=index, timestamp=self.timestamp, config=self.config))
        return result  # Original GenerationResult and metadata, unchanged.


def _publish_transcript(path: Path, text: str):
    if path.exists():
        if path.read_text(encoding="utf-8") != text:
            raise ValueError("saved transcript differs from canonical messages")
        return
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(text.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def _load(output: Path) -> tuple[dict, dict]:
    """Integrity validation independent of the current checkout and provider."""
    plan = _read(output / "plan.json")
    config = _validate_plan(plan)
    completed = {}
    # Include partial/failed/interrupted records in checksum validation.
    for path in output.rglob("*.json"):
        _read(path)
    # Validate complete inputs, ownership and metadata even in partial runs.
    with TemporaryDirectory(prefix="situated-pilot-inspection-") as temporary:
        prompt_directory = Path(temporary)
        _snapshot_prompts(plan, prompt_directory)
        for conversation in plan["conversations"]:
            directory = output / conversation["run_id"]
            responses = [i for i in range(8) if (directory / "turns" / f"{i:02d}" / "response.json").exists()]
            if responses != list(range(len(responses))):
                raise ValueError("saved turns must form a contiguous history")
            if not responses:
                continue
            timestamp = _read(directory / "session.json")["started_at"]
            state = _ConversationRecording(plan=plan, conversation=conversation, directory=directory,
                prompt_directory=prompt_directory, timestamp=timestamp, provider_factory=None, readonly=True)
            for index in responses:
                saved = _read(directory / "turns" / f"{index:02d}" / "response.json")
                state.generate(conversation["turn_speakers"][index], saved["request"]["base_prompt"], task_name="agent_reply")
    for conversation in plan["conversations"]:
        directory = output / conversation["run_id"]
        path = directory / "result.json"
        if not path.exists():
            continue
        record = _read(path)
        run = ConversationRun.model_validate(record["run"])
        expected_ids = tuple(plan["personas"][s]["character_id"] for s in conversation["speaker_order"])
        if (record["condition"] != conversation["condition"] or run.run_id != conversation["run_id"]
                or run.status != "completed" or run.turn_count != 8 or run.character_ids != expected_ids
                or run.topic != conversation["topic"] or run.seed != config.seed
                or run.model_selection != config.model_selection or run.provider != config.provider
                or run.prompt_variant != config.prompt_variant or run.trait_amplification != "off"
                or run.prompt_template_sha256 != plan["base_template_sha256"]):
            raise ValueError("saved conversation binding mismatch")
        for index, message in enumerate(run.messages):
            response = _read(directory / "turns" / f"{index:02d}" / "response.json")
            original = GenerationResult.model_validate(response["generation_result"])
            binding = plan["personas"][conversation["turn_speakers"][index]]
            if message != _message(original, binding=binding, run_id=run.run_id, index=index,
                                   timestamp=run.created_at.isoformat(), config=config):
                raise ValueError("saved message differs from the original provider result")
        text = _transcript(run, conversation)
        if record["transcript_sha256"] != _digest(text.encode("utf-8")):
            raise ValueError("transcript checksum mismatch")
        if (directory / "transcript.md").exists() and (directory / "transcript.md").read_text(encoding="utf-8") != text:
            raise ValueError("saved transcript differs from canonical messages")
        completed[run.run_id] = run
    return plan, completed


def _transcript(run: ConversationRun, conversation: dict) -> str:
    return (f"Experimental condition: {conversation['condition']}; scenario: {conversation['scenario_id']}.\n"
            "Prompt-template hash below identifies base templates only; complete inputs are in turns/*/response.json.\n\n"
            + _render_transcript(run))


def _snapshot_prompts(plan: dict, directory: Path) -> None:
    for name in PROMPT_SOURCES[plan["config"]["prompt_variant"]]:
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(plan["sources"]["prompts/" + name]["content"].encode("utf-8"))


def execute(output: Path = ROOT / OUTPUT, *, project_root: Path = ROOT, resume: bool = False,
            retry_turn: str | None = None, retry_reason: str | None = None,
            provider_factory: Callable[[ModelSelection], LLMProvider] = _default_provider):
    if retry_turn and (not resume or not retry_reason or not retry_reason.strip()):
        raise ValueError("retry requires --resume and --retry-reason")
    if retry_reason and not retry_turn:
        raise ValueError("retry reason requires --retry-turn")
    if not resume:
        plan = prepare(project_root=project_root)
        output.mkdir(parents=True, exist_ok=False)
        _write(output / "plan.json", plan)
    with _lock(output):
        plan, completed = _load(output)
        config = _validate_plan(plan)
        current = prepare(project_root=project_root)
        for key in ("git_revision", "sources", "config", "personas", "conversations"):
            if current[key] != plan[key]:
                raise ValueError(f"source/revision drift: {key}; restore the generating checkout")
        unresolved = []
        for conversation in plan["conversations"]:
            directory = output / conversation["run_id"]
            for index in range(8):
                turn = directory / "turns" / f"{index:02d}"
                if list(turn.glob("attempt_*")) and not (turn / "response.json").exists():
                    unresolved.append(f"{conversation['run_id']}:{index}")
        if any(turn != retry_turn for turn in unresolved):
            raise ValueError(f"unresolved turn(s): {', '.join(unresolved)}; inspect before explicit technical retry")
        if retry_turn and retry_turn not in unresolved:
            raise ValueError("retry must identify an attempted turn with no saved response")
        with TemporaryDirectory(prefix="situated-pilot-prompts-") as temporary:
            prompt_directory = Path(temporary)
            _snapshot_prompts(plan, prompt_directory)
            for conversation in plan["conversations"]:
                directory = output / conversation["run_id"]
                if conversation["run_id"] in completed:
                    _publish_transcript(directory / "transcript.md", _transcript(completed[conversation["run_id"]], conversation))
                    continue
                directory.mkdir(exist_ok=True)
                session_path = directory / "session.json"
                if not session_path.exists():
                    _write(session_path, {"run_id": conversation["run_id"], "started_at": _now()})
                timestamp = _read(session_path)["started_at"]
                attempt = directory / f"execution_{len(list(directory.glob('execution_*'))) + 1:03d}"
                attempt.mkdir()
                _write(attempt / "started.json", {"started_at": _now(), "git_revision": current["git_revision"],
                                                 "git_status": current["git_status"], "retry_turn": retry_turn,
                                                 "retry_reason": retry_reason})
                state = _ConversationRecording(plan=plan, conversation=conversation, directory=directory,
                    prompt_directory=prompt_directory, timestamp=timestamp, provider_factory=provider_factory,
                    retry_turn=retry_turn, retry_reason=retry_reason)
                participants = []
                for slug in conversation["speaker_order"]:
                    binding = plan["personas"][slug]
                    participants.append(ConversationParticipant(
                        persona=Persona.model_validate_json(plan["sources"][binding["path"]]["content"]),
                        provider=RecordingMotivationAdapter(state, slug), provider_name=config.provider,
                        model_selection=config.model_selection,
                    ))
                try:
                    run = simulate_chat(participants=participants, speaker_selector=RoundRobinSelector(),
                        topic=conversation["topic"], turn_count=config.turn_count, seed=config.seed,
                        run_id=conversation["run_id"], timestamp=datetime.fromisoformat(timestamp),
                        prompt_variant=config.prompt_variant, trait_amplification=config.trait_amplification)
                    text = _transcript(run, conversation)
                    _write(directory / "result.json", {"condition": conversation["condition"],
                        "completed_at": _now(), "run": run.model_dump(mode="json"),
                        "transcript_sha256": _digest(text.encode("utf-8"))})
                    _publish_transcript(directory / "transcript.md", text)
                    _write(attempt / "outcome.json", {"status": "completed", "completed_at": _now()})
                except BaseException as error:
                    if not (attempt / "outcome.json").exists():
                        _write(attempt / "outcome.json", {
                            "status": "interrupted" if isinstance(error, (KeyboardInterrupt, SystemExit)) else "failed",
                            "stopped_at": _now(), "error_type": type(error).__name__, "error": str(error),
                        })
                    raise


def inspect(output: Path = ROOT / OUTPUT, *, view: str = "report") -> str:
    plan, completed = _load(output)
    lines = [f"Completed conversations: {len(completed)}/4.", ""]
    for conversation in plan["conversations"]:
        run_id = conversation["run_id"]
        if view == "report" and run_id in completed:
            lines += [_transcript(completed[run_id], conversation)]
        else:
            lines += [f"{run_id}: {'completed' if run_id in completed else 'incomplete'}"]
            for index in range(8):
                directory = output / run_id / "turns" / f"{index:02d}"
                status = "pending"
                if (directory / "response.json").exists():
                    status = "response saved"
                elif list(directory.glob("attempt_*")):
                    latest = sorted(directory.glob("attempt_*"))[-1]
                    status = _read(latest / "outcome.json")["status"] if (latest / "outcome.json").exists() else "interrupted/unknown"
                lines += [f"  turn {index}: {status}"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dry-run", "generate", "inspect"))
    parser.add_argument("--output", type=Path, default=ROOT / OUTPUT)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--retry-turn", help="e.g. S1-A:2 (zero-based turn index)")
    parser.add_argument("--retry-reason")
    parser.add_argument("--view", choices=("report", "status"), default="report")
    args = parser.parse_args(argv)
    if args.mode != "generate" and (args.live or args.resume or args.retry_turn or args.retry_reason):
        parser.error("execution flags require generate")
    try:
        if args.mode == "dry-run":
            plan = prepare()
            print(json.dumps({key: value for key, value in plan.items() if key not in ("sources", "prepared_at")}
                             | {"provider_requests": 0, "output_created": False}, indent=2))
        elif args.mode == "inspect":
            print(inspect(args.output, view=args.view), end="")
        else:
            if not args.live:
                parser.error("generate requires --live; use dry-run for offline preflight")
            execute(args.output, resume=args.resume, retry_turn=args.retry_turn, retry_reason=args.retry_reason)
            print(inspect(args.output, view="status"), end="")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Stopped: {error}\nInspect saved records before resuming; no automatic retry.\n")
    return 0
