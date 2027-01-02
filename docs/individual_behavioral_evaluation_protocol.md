# Individual behavioral evaluation v1

Status: prepared for an exploratory human review; no live responses collected
by the implementation task. Commit this protocol, configuration, runner, and
tests before the owner runs the live command. Do not edit Personas, prompts,
conditions, or rubric after seeing responses within this experiment version.

## Question and scope

Do the existing Persona-conditioned agents display different reasoning
priorities and recommendations when responding individually, without peer
messages? This is a small development probe, not a validated benchmark,
personality test, causal study, or recognizability experiment. It does not
establish authentic fictional identity or canonical fidelity.

The design is four existing live Personas × three shared topics = twelve
successful generations. Each cell has one sample, so within-character
variability and reliable quantitative differences cannot be estimated. The
Little Prince and Layton use manually curated profiles and summary-based
evidence; Sherlock and Poirot have a different corpus/extraction history.
Differences in evidence and construction limit cross-character interpretation.

## Frozen generation conditions

`configs/evaluation/individual_behavioral_v1.yaml` defines the ordered slugs
`sherlock`, `poirot`, `layton`, `little_prince`. Resolve `live_persona_path`
through `configs/characters.yaml`; never substitute mock fixture Personas.
The runtime validates catalog identity and renders existing `dialogue_v3`
templates without modification. Shared instructions are exactly the existing
Persona system template, dialogue policy, and turn template; the extra shared
instruction string is empty. English is the intended output language. There
is no translation call or selective regeneration for language noncompliance;
record such deviations in the human review.

Requested provider: Copilot; selection mode: Fusion; tier: Standard;
requested routing identifier: `fusion`; no fixed model requested. Fusion
routing and generation are not deterministic. The saved response-model
attribution, its missing/ambiguous status when applicable, API-call usage
events, token counters, request IDs, and other existing metadata are the
observations. Do not infer the actual response model from the routing label,
usage-event order, or a requested model. One successful trial means one call
to the provider abstraction; Fusion may perform multiple underlying calls,
and SDK-internal retries are not observable through this adapter.

Every request has `history=[]`, `turn_index=0`, Trait Amplification off,
no scenario information policy, no behavioral extension, no memory retrieval,
and no extra character-specific objectives. No automatic judges run.
Each trial constructs a fresh provider. Existing Copilot generation creates
an empty-mode client and a fresh session in a temporary directory, disables
configuration discovery, tools, MCP servers, custom agents, and infinite
sessions, then disconnects and stops it. Responses from earlier trials are
never passed into subsequent requests. The ordinary multi-participant
conversation service and its validation remain unchanged.

## Topics and order

The YAML contains the exact requested English texts and no correct answers
or expected character responses. T1 (missing letter) and T3 (garden promise)
are new development probes. T2 (library funding) deliberately repeats the
previous library discussion topic; this reuse must be acknowledged when
interpreting it. Earlier group runs are supplementary context, not controlled
matched experimental conditions.

Execution is topic-major T1, T2, T3, with the four characters in YAML order
within each topic. Record this order and each attempt's timestamps. Fixed
execution order is a possible temporal/routing confound, not random assignment.
An independent, fixed-seed shuffle gives a different review order within each
topic, avoiding direct exposure of the character order. This seed controls
only review presentation, never generation. Review labels remain stable for
partial and completed runs.

## Human review procedure

1. Inspect completion status and metadata first. Preserve failures, refusals,
   language deviations, and apparently undesirable responses. Do not cherry-pick.
2. Export `review` and share only that file with the initial reviewer, without
   the private answer key, canonical report, directory, or trial metadata.
   Check it for residual explicit identity disclosures before sharing; document
   any additional manual redactions in a separate review copy and redaction log.
3. Read the four responses together for each topic. Note observable priorities,
   proposed actions, justifications, relationships, and uncertainty. Cite exact
   response excerpts and label IDs; distinguish observations from interpretation.
4. After the initial blind observations, use the separate answer key and captured
   Persona source to assess Persona support. Do not claim that the Persona-aware
   stage remains blind. Reference a concrete Persona field/item for support or
   contradiction. Assess all five dimensions separately; do not sum them into
   an overall validated score. Use N/A only with an opportunity explanation.
5. Compare across topics and write a short account of consistencies, exceptions,
   and plausible alternative explanations. Keep general quality concerns in a
   separate notes column. If multiple reviewers are available, record independent
   assessments before discussing disagreements; do not invent agreement data.

The review view removes speaker metadata and case-insensitive occurrences of
known full names, common short names, catalog IDs, and slugs, wherever they
occur. It keeps topic text and response prose. It is simple anonymization,
not full style neutralization: syntax, catchphrases, metaphors, occupations,
indirect allusions, or unknown aliases can still disclose identity. Canonical
responses are never rewritten. Redaction can remove substantive references;
consult the original after the blind stage and record material effects.

## Rubric fixed before generation

Use these categories for each dimension:

| Category | Anchor |
| --- | --- |
| 0 | Absent despite a relevant opportunity; cite the opportunity and the observed omission or contrary evidence. |
| 1 | Present but generic or weakly distinctive; quote the response and explain the limited Persona support or differentiation. |
| 2 | Clear, contextually meaningful and Persona-supported; quote the choice/reasoning and cite the captured Persona item. |
| N/A | No relevant opportunity in this response/topic; give a reason. Not a substitute for missing data. |

These are qualitative evidence labels, not interval measurements. A 0 here
is not necessarily a poor-quality answer. Generic good practice can be good
advice while weak evidence of behavioral differentiation. A 2 needs meaningful
behavioral evidence, not merely a name, accent, catchphrase, or stylistic flourish.
Do not require a different conclusion from each character.

| Separate dimension | Evidence to examine |
| --- | --- |
| 1. Character-specific reasoning priorities | What is attended to first, what matters, how facts and concerns are weighted, and which Persona-supported reasoning habits shape the rationale. |
| 2. Decision-making and practical recommendations | What action, sequence, tradeoff, or justification is proposed and how the Persona shapes the choice; distinguish proposed actions from claimed completed acts. |
| 3. Attention to human and relational consequences | Whose needs, trust, dignity, obligations, feelings, or relationships receive attention, and whether that attention changes the recommendation or rationale. |
| 4. Context-appropriate uncertainty and evidence discipline | How unknowns, alternative explanations, needed evidence, proportional confidence, and revision conditions are handled in a Persona-supported way. Track generic correctness separately. |
| 5. Distinctiveness beyond speaking style | Whether priorities, decisions, reactions, or justifications remain meaningfully differentiable when identity cues and surface phrasing are discounted. |

For every cell retain: topic, review label/trial ID, dimension, category,
response quotation(s), relevant opportunity, interpretation, captured Persona
field/item (or lack of support), and reviewer/assessment date. Record missing
responses as missing, not N/A. A recommended worksheet row is:

| Topic/label | Dimension | Category | Response evidence and opportunity | Persona support | Interpretation | Separate quality/deviation notes |
| --- | --- | --- | --- | --- | --- | --- |
| Fill after collection | 1–5 | 0/1/2/N/A | Exact excerpt + why relevant | Captured field/item | Behavioral significance and limits | Optional |

Behavioral differentiation concerns differences in priorities, decisions and
justifications. Quality concerns helpfulness, factual restraint and coherence.
Disagreement concerns incompatible conclusions. Recognizability concerns
correct blind identity attribution, which is not measured by this rubric.
Canonical fidelity concerns correspondence to the source character, which a
Persona-supported response alone cannot establish. Shared reasonable conclusions
must not be penalized; examine how and why the agents reach them.

## Exploratory interpretation

- Generic individual replies suggest that Persona conditioning or the elicitation
  topics may need refinement; this design cannot isolate which factor matters.
- Distinctive individual replies alongside weak group differentiation motivate
  a future orchestration experiment with controlled matched conditions.
- Mixed findings require further investigation across topics, repeated samples,
  or conditions before selecting an intervention.

These are diagnostic interpretations, not causal conclusions. Provider routing,
small sample size, heterogeneous Persona construction, topic opportunities,
reviewer expectations, and the lack of matched historical group conditions
are alternative explanations. Do not claim statistical significance, stable
rankings, or that removing peers caused any observed difference.

## Artifacts and integrity

Default output: `outputs/evaluation/individual_behavioral_v1/`.
Dry-run prints preflight JSON and creates no output directory. Live execution
exclusively creates the output and `plan.json`, containing source contents and
SHA-256 digests for the configuration, catalog, live Personas, ordered prompt
templates, protocol, runner and relevant runtime implementation. It records
Git HEAD, dirty status, the exact twelve rendered prompts, topic texts, stable
trial IDs, source bindings, aggregate template fingerprint, and planned order.
Uncommitted source snapshots are captured, but commit before live collection.
The Git revision is the generating checkout revision, not a fixed model claim.

Each `trials/Tn_slug/attempt_NNN/started.json` precedes any provider call and
records time, planned order, attempt number, revision/status, and retry rationale.
`outcome.json` records success or failure. A successful immutable `result.json`
contains the original Message, all provider metadata, timestamps, status, and
prompt fingerprint. Failed validation also preserves any returned GenerationResult.
An interrupted attempt with no outcome has unknown status, never assumed pending.
Files use checksummed JSON envelopes and atomic exclusive publication. Checksums
detect accidental corruption, not malicious tampering. An OS lock prevents
concurrent execution; partial output initialization and corrupt files fail closed.
Actual execution order can be reconstructed from started timestamps and attempt
numbers, including explicit retries. There is no hidden retry loop.

Reports are rendered read-only from captured inputs and validated saved results;
redirect stdout to create readable files. They support incomplete runs. No
provider is constructed by inspection or preflight. Keep the answer key private.

## Operator commands (from repository root)

Offline preparation:

```bash
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py dry-run
PYTHONPATH=src .venv/bin/python -m pytest tests/test_individual_behavioral_evaluation.py
```

After the owner commits the protocol and prepares existing Copilot authentication,
explicitly collect live responses (not executed during implementation):

```bash
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py generate --live
```

Read-only inspection and exports, with no additional generation:

```bash
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py inspect --view status
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py inspect --view report > outputs/evaluation/individual_behavioral_v1/report.md
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py inspect --view review > outputs/evaluation/individual_behavioral_v1/review.md
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py inspect --view key > outputs/evaluation/individual_behavioral_v1/answer_key.md
```

A second ordinary live command refuses the existing output directory. To continue
only never-attempted trials after a clean interruption between trials:

```bash
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py generate --live --resume
```

First inspect status and the failed/interrupted attempt. If there is a saved
`result.json`, it is always skipped and cannot be retried. If a call might have
completed remotely or a `returned_result` exists, preserve it and resolve the
ambiguity before deciding whether a new call is justified. Never retry because
an answer is undesirable. An operator may explicitly retry one incomplete trial
for a documented technical failure, accepting that a remote call may already have
occurred. For example, replace the ID and reason with the actual failure:

```bash
PYTHONPATH=src .venv/bin/python scripts/individual_behavioral_evaluation.py generate --live --resume --retry-trial T1_sherlock --retry-reason 'Documented technical failure after inspecting attempt_001; possible remote completion acknowledged'
```

All prior attempts remain. There can therefore be more than twelve attempted
requests, but at most one saved successful completion per planned trial. Resume
requires unchanged source snapshots and Git revision. Restore the generating
checkout/sources to resume; do not delete results or copy them into a newly
claimed experiment. Corruption or partial initial plan publication requires
manual recovery from preserved files/backups, not automatic regeneration.

## Scientific context

The references motivate attention to more than surface style and to contextual
behavior; this protocol does not reproduce or validate their benchmark methods.

- [InCharacter (ACL 2024)](https://aclanthology.org/2024.acl-long.102/)
  evaluates personality fidelity through interviews and psychological scales;
  the present three-topic probe does not administer those scales.
- [PersonaGym (Findings EMNLP 2025)](https://aclanthology.org/2025.findings-emnlp.368/)
  studies persona adherence across environments with automatic evaluation;
  this task uses a small fixed set and human review, without judge calls.
- [Character is Destiny (Findings EMNLP 2025)](https://aclanthology.org/2025.findings-emnlp.813/)
  evaluates persona-driven decisions against literary decision points;
  our original scenarios have no canonical decision labels or correct answers.
- [Persona Inconstancy (C3NLP, ACL 2024)](https://aclanthology.org/2024.c3nlp-1.2/)
  examines instability and conformity in cultural-persona collaboration;
  it motivates a peer-free diagnostic but does not establish the cause here.
- [CoSER (ICML 2025)](https://proceedings.mlr.press/v267/wang25dk.html)
  uses established characters and situated book scenes for role simulation;
  this task neither adds situated motivations nor changes the existing runtime.
