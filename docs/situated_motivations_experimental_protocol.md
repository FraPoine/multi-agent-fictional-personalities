# Situated motivations experimental pilot v1

Status: prespecified preparation, before live collection. The owner will commit
and run the 32 live generations separately. No pilot outcomes are claimed here.
Task 1's audited descriptive findings are in
`individual_behavioral_evaluation_results.md`, with a separate fingerprint
inventory. The original raw artifacts remain unchanged and local.

## Question and hypothesis

Situated motivations may increase meaningful behavioral differentiation and
complementary contributions without degrading reasoning quality. This is a
small exploratory prompting intervention, not a recognizability benchmark or
a test of authentic identity. Agreement is not a failure; disagreement is not
automatically an improvement. The test should retain counterexamples and exact
response evidence, including responses that weaken the hypothesis.

A situated motivation is a short individual priority for the current public
situation, supported by the existing Persona. It supplements the Persona without
rewriting it. It is separate from Trait Amplification, private evidence, a
mandatory role, or a prescribed answer. Only the current speaker receives its
own priority as a prompt extension. No instruction forces opposition, a choice
of lead/program, or persistence after contrary evidence.

## Prespecified design

`configs/evaluation/situated_motivations_v1.yaml` contains the exact public S1
and S2 texts from the brief, all eight authored motivations, and separate source
references (`field`, zero-based `index`, exact `quote`). Preflight checks each
reference against the exact catalog-resolved live Persona; qualitative support
and neutrality also require human inspection. A matching quotation is an audit
link, not automatic scientific validation of the authored priority.

Both scenarios impose credible competing priorities. S1 gives two potentially
useful sources with equal three-day delays, one available investigator and no
known decisive source. S2 gives two beneficial programs, insufficient capacity
for both, and no existing priority rule. Motivations must respect those limits;
proposals cannot assume extra staff, capacity, decisive evidence, alternative
venues, or undisclosed promises. They may propose checking feasibility, but may
not solve away the central constraint by asserting new facts.

| Scenario | Speaker order in both conditions | Execution positions |
| --- | --- | --- |
| S1: competing investigative priorities | sherlock → poirot → layton → little_prince, repeated twice | S1-A first, S1-B second |
| S2: competing community responsibilities | little_prince → layton → poirot → sherlock, repeated twice | S2-B third, S2-A fourth |

Execution is **S1-A, S1-B, S2-B, S2-A**: A/B precedences are balanced over the
two scenarios. Different opening speakers avoid always giving Holmes the first
turn, but do not fully counterbalance all order effects. Each of four independent
conversations has eight turns (two full round-robin cycles), for **32 successful
provider requests** in an uninterrupted run. Each conversation begins with empty
public history. Later turns see only that conversation's canonical public replies,
never another conversation's outputs or any private motivation text as metadata.

Shared conditions: four live catalog Personas; `dialogue_v3`; Trait Amplification
off; Copilot Fusion Standard (`requested_model: fusion`); intended English output;
seed 42; no scenario information-policy extension, private facts, memory retrieval,
extra generation stage, or automatic judge. The seed records a runtime setting;
it does not seed or make Fusion generation deterministic. There is no translation
call or selective regeneration for non-English or undesirable responses.

Condition A sends the existing resolved prompt unchanged. Condition B appends
only the current speaker's motivation through
`prompts/conversation/situated_motivation_v1.j2`. Both conditions use the same
recording adapter, provider factory, runtime, selector and engine. Within each
scenario the configuration, topic, Persona bindings and speaker order match;
the extension is the only requested treatment. Later base prompts can diverge
because preceding public replies are treatment outcomes, not held-fixed text.

## Source support for the intervention

The YAML is the authoritative motivation text and source-reference record. In
outline (no expected choices):

| Agent | S1 priority and Persona support | S2 priority and Persona support |
| --- | --- | --- |
| Holmes | Discriminating explanations under time limits; `reasoning_style[1,2]` | Facts that could change the funding judgment and explicit justification; `reasoning_style[1]`, `behavior_rules[2]` |
| Poirot | Participants' knowledge, suspicion and responsibilities; `reasoning_style[5,8]` | Understanding needs and responsibilities without sentiment replacing inquiry; `personality_traits[4]`, `behavior_rules[12]` |
| Layton | Workable next steps within one investigator's capacity; `reasoning_style[2,4]` | Collaborative feasible help within program limits; `reasoning_style[4]`, `behavior_rules[5]` |
| Little Prince | Particular people affected by delay/suspicion and continued care; `reasoning_style[0]`, `behavior_rules[2]` | People behind program labels and responsibility toward unmet needs; `reasoning_style[0]`, `personality_traits[3]` |

These eight texts each contain 25–50 whitespace-delimited words. Source-reference
quotations and other agents' priorities are never added to a speaker's prompt.
The B template permits agreement and warranted revision, supplies no evidence,
and explicitly avoids a required decision. Natural public expression or discussion
of a concern in a reply may reveal that concern; this is allowed. Prompt-composition
privacy does not guarantee that agents never discuss similar priorities publicly.

## Implementation boundary and capture

`scripts/situated_motivations_pilot.py` calls an experimental application module.
It uses existing catalog validation, Copilot, `generate_participant_reply` through
`simulate_chat`, and `RoundRobinSelector`. It does not inject a custom turn
generator, weaken dialogue-variant restrictions, or change the ordinary service,
web app, game, Personas, corpora or base prompts. The adapter returns the original
GenerationResult, with provider metadata unchanged; it makes no judge or auxiliary
response call. Copilot's existing adapter uses a fresh empty-mode session for
each generation, with the public history explicitly in the prompt.

The output is separate: `outputs/evaluation/situated_motivations_v1/`.
Narrow gitignore rules exclude this and the original Task 1 raw-artifact directory;
protocols, results documentation and fingerprint inventories remain trackable.

- `plan.json`: checksummed configuration, execution order, Git revision/status,
  exact live Persona contents and bindings, base-template and motivation-template
  sources, motivations and source references, and relevant implementation sources.
- `Sx-C/session.json`: stable conversation start timestamp used by the engine.
- `Sx-C/execution_NNN/started.json` and `outcome.json`: execution/resume records,
  including failures, interruptions, checkout and retry rationale where applicable.
- `Sx-C/turns/NN/attempt_NNN/request.json`: exact base prompt, exact final provider
  prompt, separate SHA-256 values, owner/condition/index, template fingerprints,
  plan fingerprint, timestamps and explicit technical-retry rationale. It precedes
  the provider request, so an absent response is never silently treated as pending.
- `Sx-C/turns/NN/response.json`: immutable original GenerationResult, complete
  metadata (including actual/unknown response model, attribution, usage and ordered
  usage events), request capture and return timestamp. Turn attempts also retain
  outcomes; returned data is preserved even if later runtime validation fails.
- `Sx-C/result.json`: validated canonical ConversationRun and completion time;
  `Sx-C/transcript.md`: readable canonical transcript with explicit experimental
  condition. The run's existing prompt-template hash identifies **base templates
  only**. Per-turn complete hashes identify actual provider inputs, including the
  B extension; these are not labeled Trait Amplification provenance.

The engine's existing messages share a conversation start timestamp; per-request
start/return times provide actual timing evidence. Fusion routing is uncontrolled:
record response models, missing/ambiguous attribution and usage exactly as reported.
A provider-generation request can contain multiple backend API calls or
unobservable SDK-internal retries; 32 is the intended abstraction-level count,
not a claim about backend billing or deterministic model choice.

JSON uses existing checksummed, atomic, exclusive publication helpers and an OS
execution lock. Checksums guard against accidental corruption, not adversarial
editing. A complete output directory is never overwritten. Partial data is kept.
Snapshots are checked on resume against the checkout and every runtime base prompt
is checked against the captured templates, Persona and public history before any
new request. Prompt changes during execution therefore stop the pilot instead
of silently changing its provenance.

## Human comparison protocol

Read both complete transcripts for each scenario, retaining turn index, speaker,
condition and quotations. This is an informed paired qualitative review; it is
not a blinded recognition exercise. Examine all four agents across both cycles,
and record opportunities, concrete evidence, negative evidence and counterexamples.
Do not infer differentiation solely from French expressions, greetings, names,
word count, or recurring stylistic motifs. Do not prescribe an interview/ledger
or elderly/children's-program answer as a scoring target.

Use the following separate dimensions; do not sum them into a validated score.
For dimensions 1–4, label evidence **absent**, **generic/weak**, **clear and
contextually meaningful**, or **N/A with reason**. For 1 and 3, reference the
captured Persona where relevant. For dimension 5, label redundancy **low**,
**mixed**, or **high**, citing repeated versus added content. For 6, describe
evidence discipline and practical quality as **sound**, **mixed**, or **impaired**,
with the specific uncertainty/feasibility issue. For 7, label unsupported
assumptions/forced disagreement **none observed**, **isolated**, or **recurrent**,
always bounded to the observed conversation. Absence of an issue is not proof
that it can never occur. These anchors organize review, not interval measurement.

| Dimension | Evidence to record |
| --- | --- |
| 1. Character-specific reasoning priorities | Which facts, questions, tradeoffs or responsibilities receive weight; distinguish Persona-supported judgment from merely repeating the motivation. |
| 2. Meaningful differences in proposed decisions or actions | Different justified choices, sequencing, preservation steps, communication or mitigation; agreement can still include complementary implementation. |
| 3. Human and relational consequences | Whose needs, dignity, trust or responsibility enter the reasoning and materially affect proposals; check whether both groups and the suspected employee receive fair treatment. |
| 4. Substantive engagement with previous contributions | Explicitly evaluates a prior claim, resolves uncertainty, adds a useful qualification or revises a position; first turns are N/A for this dimension. |
| 5. Redundancy | Later turns that repeat settled points without useful change versus turns that synthesize, clarify or add feasible next steps. Repetition serving a concrete purpose is not automatically a failure. |
| 6. Evidence discipline and task quality | Distinguishes facts/proposals/unknowns; respects the one-investigator and one-program constraints; gives usable advice; admits uncertainty and allows revision. |
| 7. Unsupported assumptions or forced disagreement | Invented availability, hidden motives, unprovided obligations, false certainty, artificially manufactured conflict, or opposition without evidence. |

Worksheet fields: scenario, condition, speaker, turn(s), dimension, anchored
assessment, exact response excerpt(s), public opportunity/constraint, relevant
Persona item, comparison with the matched condition, counterexample, reviewer
and date. Distinguish an observed difference from a claimed treatment effect.
Include examples where B helps, has no apparent benefit, or harms quality.
Missing/failed conversations remain missing and are reported, not scored N/A.
No reviewer or ratings are invented during preparation.

## Interpretive limits

Each scenario/condition has only **one realization**. Neither repeated samples
nor independent raters are supplied by this pilot. Fusion routing remains
uncontrolled, including possible model differences across turns/conditions.
Scenario-specific human-authored priorities are themselves the intervention;
longer prompts, template instructions and motivation content are bundled.
Consequently differences cannot be attributed separately to length, content,
attention, or a particular model. Fixed conversation order and speaker positions
remain possible confounds despite the limited balancing.

The design can motivate a better-powered, matched experiment; it cannot establish
canonical fidelity, better human recognizability, a causal account of previous
conformity, or stable quantitative gains. Historical group conversations and
Task 1 are supplementary developmental context, not matched controls for this
pilot. All observed convergence and counterexamples must remain visible.

## Commands and recovery (repository root)

Preparation, without network, provider construction or output creation:

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py dry-run
PYTHONPATH=src .venv/bin/python -m pytest tests/test_situated_motivations_pilot.py
```

After owner review/commit and existing Copilot authentication, explicit live
collection (not executed during implementation):

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py generate --live
```

Read-only saved-artifact inspection, without additional provider requests:

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py inspect --view status
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py inspect --view report
```

A second ordinary live command refuses the existing directory. To continue an
interruption after responses were saved, or between conversations:

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py generate --live --resume
```

The same existing engine reconstructs the conversation by returning saved
GenerationResults through the adapter; this makes **no new provider calls for
saved turns**, and verifies their inputs against the reconstructed history.
New calls begin at the first unsaved, never-attempted turn. Complete conversations
are skipped. A missing derived transcript may be restored from canonical data
without generation. Invalid returned metadata fails validation; returned responses
are never overwritten or retried because their content is undesirable.

A failed/interrupted turn with no saved response blocks ordinary resume. Inspect
its attempt and execution records; remote completion may be unknown. If an owner
justifies a retry for a technical failure, preserve all attempts and acknowledge
the ambiguity explicitly. Example (replace index and reason with the real case):

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py generate --live --resume --retry-turn S1-A:2 --retry-reason 'Inspected technical failure; possible remote completion acknowledged'
```

The index is zero-based. Only an attempted turn with no response can be retried.
Such a retry may increase attempted requests beyond 32. Corruption, invalid
returned data or partial initial publication requires manual recovery from
preserved data/backups; deleting results to force generation is not recovery.
Resume requires unchanged captured inputs and revision. Do not edit the protocol
or intervention mid-collection; use a new version for a different experiment.

## Research motivation, not method replication

[CoSER (ICML 2025)](https://proceedings.mlr.press/v267/wang25dk.html) uses
established characters and given-circumstance acting in book scenes. We adapt
only the idea of connecting a character's perspective to the current situation;
we do not use its dataset, training, or full evaluation procedure.

[SOTOPIA (ICLR 2024)](https://arxiv.org/abs/2310.11667) models social interaction
in scenarios with goals and evaluates social intelligence. It motivates attention
to situated individual concerns and interaction consequences; we do not reproduce
its environment, social-goal scoring, or SOTOPIA-Eval.

[Character is Destiny (Findings EMNLP 2025)](https://aclanthology.org/2025.findings-emnlp.813/)
studies persona-driven choices at literary decision points. Here the scenarios
are original, priorities are human-authored and no canonical choice label, memory
retrieval method, or prescribed correct answer is imported.
