# AGENTS.md

## Project name

Multi-Agent Fictional Personalities

## Purpose

This repository contains a multi-agent LLM system with two connected goals:
evaluate whether fictional-detective agents are recognizable in blind
attribution, and let those agents participate in a user-moderated game of
*Sherlock Holmes: Consulting Detective*. Recognizability remains the primary
quantitative experiment. The investigation is a second system capability and
an environment for qualitative or exploratory observations, not a replacement
scientific hypothesis.

This is an individual Track B project with system-building and behavioral-
evaluation components. It measures observable recognizability under controlled
conditions; it does not claim that an LLM authentically is, understands, or
reproduces a fictional character's identity. Development is offline-first:
complete the deterministic technical foundation, integrate a real provider
later, and run experiments and investigation sessions afterward.

## Scope and schedule

- Conversation runtime characters: Sherlock Holmes, Hercule Poirot, Professor
  Layton, and Kogoro Mori (`kogoro_mouri`; Sprint 8.4). Layton and Kogoro are
  manually curated candidates; see their `characters/` README files. The Little
  Prince (`the_little_prince`, slug `little_prince`) is the fifth ordinary
  conversation candidate, with a manually curated Persona and analytical English
  summaries of French scene evidence. No recognizability validation, investigation
  integration or validated Trait Amplification profile is provided.
- Investigation runtime characters remain Sherlock Holmes and Hercule Poirot.
- Final evaluation target: four characters. Kogoro is integrated for conversations;
  scientific evaluation remains pending. Layton and Kogoro have no scientific
  recognizability validation, and their summary-based evidence differs
  methodologically from the literary-dialogue corpora.
- Future participant configuration must support two or more agents; Sprint 5
  does not add a character.
- Basic working-version target: August 7, 2026.
- Final course deadline: September 2026

## Current offline implementation

Three English demo cases are integrated from the auditable source package in
`data/raw/investigation/english-demo-cases-app-ingestion-v2/` into validated,
spoiler-free runtime content and assets in `configs/investigation/`. Section
effects are the sole transition authority; state files declare initial values.
Authoritative text enters runtime knowledge only as `RevealedInformation` with
stable source provenance.

The normal lobby displays all three authored demos, but only Demo 1 is
launchable. Demo 2 and Demo 3 remain integrated and are intentionally deferred
for refinement after the real agents work. `create_app(include_deferred_cases=True)`
enables them for development/tests independently of synthetic compatibility cases.
Sprint 7 investigation architecture is closed; Sprint 8 activates Sherlock Holmes
and Hercule Poirot with a real LLM provider. Recognizability evaluation remains
required afterward. Synthetic cases are retained for explicit compatibility tests. Player-visible maps and floor plans
remain human-mediated. Verified resource text becomes agent-readable only
after explicit consultation. Demos 1 and 2 use public questions followed by
lazy private scoring and solution reveal; Demo 1 preserves the source's
140-point answer-element total beside its printed Holmes benchmark of 100.
Demo 3 has only an authored terminal outcome and no official-question,
scoring, solution, or generated-Final-Theory path.

Sprints 5–7 and the six-task case-catalogue integration are complete. The
repository provides both the existing conversation
CLI and a local FastAPI/Jinja web interface for deterministic mock
conversations between Sherlock Holmes and Hercule Poirot. Both delivery layers
reuse framework-independent application and runtime logic; the web path also
reuses the existing simulation and atomic conversation-persistence layers.

Completed runs persist `run.json`, `messages.jsonl`, and `transcript.md`. The
web interface provides bounded server-side validation, readable errors,
loading feedback, an ordered transcript, and visible run and artifact paths.
The verified Sprint 4 provider is `mock`, requires no API key or network
access, and does not establish real LLM persona quality or recognizability.
OpenAI-backed conversation execution was not part of Sprint 4.

The repository also contains a technical, two-character, mock-only blind-
evaluation pilot. It verifies tooling rather than persona recognizability and
does not provide scientifically interpretable results. The redesigned Sprint 6
application uses persistent leads, chronological visits, explicit globally
retained information, repeatable bounded conversations, optional reasoning,
and explicit finalization. Its deterministic mock path is fixture-backed and
offline. The normal main web application launches Demo 1 from the three authored
local `CaseDefinition` records (while explicit compatibility callers may use
the retained synthetic fixtures),
resolves the trusted opening from `case_id`, accepts physical lead references,
preserves persistent Lead/Visit chronology, presents case-aware resources with
multiple-map support, and retains completed sessions as read-only process-local
archives. There is no investigation persistence, investigation CLI, live
provider, additional long case, or final human/LLM study. *The Demise of a
Teetotaller* remains deferred.

## Sprint 5 foundation

Sprint 5 remains fully offline and requires no provider account, API key,
network access, real token/cost data, genuine rater response, or real game.
It generalized application/configuration boundaries for configurable
participants, isolated speaker choice behind `SpeakerSelector` with default
deterministic `RoundRobinSelector` behavior, and introduced structured
successful generation metadata with runtime/message propagation. It also added
validated investigation-domain entities and immutable partial session states,
and the complete offline regression passed.

The practical conversation-engine boundary may remain `simulate_chat()`; no
concrete `ConversationEngine` class is currently implemented or mandated.
A future `ConversationManager` may select speakers dynamically, but it is
outside Sprint 5. A selector owns only next-speaker choice: it must not own
generation, prompts, history, investigation reasoning, or persistence.

## High-level architecture

The system has six main stages:

1. **Corpus preparation**
   - Collect character-specific text examples.
   - Store raw text in `data/raw/`.
   - Convert raw text into structured corpus documents.

2. **Persona extraction**
   - Use a prompt-based extraction method to create one structured persona profile per character.
   - Store generated profiles in `data/personas/`.

3. **Agent runtime**
   - Instantiate one LLM agent per persona profile.
   - Generate replies using the current conversation history and the agent's persona.

4. **Conversation simulation**
   - Run multi-agent conversations on fixed topics.
   - Save transcripts and structured logs.

5. **Evaluation**
   - Build blind identification trials from generated messages.
   - Collect rater guesses.
   - Analyze accuracy, confidence intervals, and per-character confusion.

6. **Investigation (offline application workflow implemented)**
   - Let the project user select a local authored case and investigators,
     enter case-defined physical references, revisit semantic leads, and
     disclose information explicitly.
   - Resolve `CaseDefinition` by server-owned `case_id`, snapshot its opening,
     and use `create_session`, `visit_case_lead`, `visit_lead`, `reveal_information`,
     `continue_lead_discussion`, optional reasoning-record operations, and
     `finalize_lead_investigation` as the authoritative stateless API.
   - Store chronological visits and bounded immutable `ConversationRun`
     segments; project same-lead history explicitly with no hidden memory.
   - Keep IDs service-owned, references session-scoped, and failures atomic.
     Analyses, hypotheses, and decisions never gate navigation or completion.

## Coding conventions

- Keep reusable code under `src/`.
- Keep executable entry points under `scripts/`.
- Keep prompts under `prompts/`.
- Do not hard-code long prompts inside Python functions.
- Use config files for models, seeds, character sets, and experimental conditions.
- Use YAML configuration files and Pydantic schemas.
- Load secrets from environment variables; never commit API keys.
- Every run should produce a structured log.
- Errors should fail loudly unless they are explicitly handled and logged.

## Important entities

- `Character`: source fictional character.
- `CorpusDocument`: text evidence associated with one character.
- `PersonaProfile`: structured persona extracted from the corpus.
- `Agent`: runtime instance of a persona profile.
- `ConversationRun`: one complete simulation.
- `Message`: one generated chat message.
- `EvaluationTrial`: one anonymized rater task.
- `RaterResponse`: one rater answer.
- Investigation entities include `InvestigationSession`, `InvestigationLead`,
  `LeadVisit`, `RevealedInformation`, `EvidenceReference`, optional
  `AgentAnalysis`, `Hypothesis`, `GroupDecision`, and `FinalTheory`.

## Investigation development checks

The mock investigation path requires no network or API key. Stable task names
select committed fixtures; do not make fixture selection depend on call order.
Run `PYTHONPATH=src .venv/bin/python -m pytest
tests/test_investigation_lead_finalization.py` for the redesigned flow and
`PYTHONPATH=src .venv/bin/python -m pytest` for the complete regression. Do not
add persistence or delivery concerns to the application service.

## Minimal success criterion

A fresh clone of the repository should eventually support a command like:

```bash
bash scripts/smoke_test.sh
```

That command should run a toy end-to-end pipeline and write logs to a documented location.

The first implementation milestone is narrower: a CLI command generates a validated persona JSON from a processed Sherlock Holmes or Hercule Poirot corpus and uses it to produce one saved agent response.
