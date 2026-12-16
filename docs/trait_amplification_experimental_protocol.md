# Trait Amplification: exploratory experimental protocol (Task 4)

Defined on 2026-12-16 against implementation checkpoint
`ebaae9fead43582b0a38122ff738a3632b7f4ef8`, before reviewing new amplified
outputs. This protocol must be committed as
`docs(evaluation): define trait amplification experimental protocol` before
results analysis. Generation is a subsequent manual operator step. No live
requests or new conversation evaluations were performed during preparation.

This is an operator/evaluation document containing solution references. Do not
supply it or the ground truth to agents or recognition participants.

## Objective and hypotheses

Test whether behavioral amplification makes character priorities and interactions
more distinctive while preserving reasoning and evidence discipline. Improvement
is uncertain. Profile adherence alone does not demonstrate recognizability,
canonical fidelity or authentic character identity. Recognizability remains the
project's primary quantitative experiment; this is a small development comparison.

| Hypothesis | Evidence to examine in each matched pair | Counterevidence |
|---|---|---|
| H1: More distinctive reasoning priorities | Contextually meaningful differences in what characters notice, test and prioritize | Generic sound reasoning shared across characters; merely restating profile instructions |
| H2: More distinctive interaction and decisions | Useful differences in questions, responses, collaboration and practical choices | Formulaic invitations, imposed roles, or identical plans with different phrasing |
| H3: Less redundancy | Less re-summary and more useful integration or concise acknowledgment, especially turns 3–5 | Repeated plans, questions or caveats; apparent novelty without consequence |
| H4: Preserved accuracy and solution quality | Supported leading account, integration and calibrated uncertainty in both conditions | Invented facts, lost constraints, ownership errors or worse-supported conclusions |
| H5: No increase in stereotypes or artificial disagreement | Behavioral changes without more catchphrases, theatrical mannerisms or gratuitous objections | Increased linguistic caricature, invented conflict or needless questions |

## Initial matrix and controls

A is Distributed baseline (`off`); B is Amplified distributed (`behavioral_v1`,
mechanism `behavioral_amplification_v1`). Both use Dialogue V3. Generate four
fresh conversations; historical Distributed Information runs provide supplementary
context only and cannot serve as the matched A controls.

| Scenario / version | Mode | Rotation | Condition | Turns | Planned run ID |
|---|---|---|---|---:|---|
| Missing Museum Register / 1 | distributed | 0 | A: off | 6 | `amp-missing_museum_register-r0-off-001` |
| Missing Museum Register / 1 | distributed | 0 | B: behavioral_v1 | 6 | `amp-missing_museum_register-r0-behavioral_v1-001` |
| Apprentice's Mistake / 1 | distributed | 0 | A: off | 6 | `amp-apprentices_mistake-r0-off-001` |
| Apprentice's Mistake / 1 | distributed | 0 | B: behavioral_v1 | 6 | `amp-apprentices_mistake-r0-behavioral_v1-001` |

Hold these inputs constant within each pair:

- Exact Persona source bytes and identities: Sherlock Holmes (`sherlock_holmes`),
  Hercule Poirot (`hercule_poirot`), Professor Layton (`professor_layton`).
- Actual order: Holmes, Poirot, Layton, Holmes, Poirot, Layton. The CLI uses the
  default round-robin selector; seed is explicitly 42.
- Scenario version/content, public background/objective/candidate explanations,
  distributed mode, allocation and rotation 0: Holmes owns `package_a`, Poirot
  `package_b`, Layton `package_c`. Everyone receives public evidence and prior
  public messages; private packages do not automatically become shared.
- Dialogue V3 source bytes and scenario-context/information-policy source bytes.
- Copilot provider, Fusion selection, Standard tier, no fixed requested model;
  six total turns (two per character), canonical English, no translation.
- Same implementation checkout and local provider setup; record execution times
  and any changes. Do not edit Personas, profiles, templates, policies or scenarios
  between cells.

The sole intentional treatment is the amplification extension. Its additional
prompt length, common safeguards and character preferences are one bundled
intervention. Different histories after the first reply are consequences of
generation, not inputs that can be held identical throughout the conversation.
Run IDs/timestamps necessarily differ. Fusion routing and provider sampling are
uncontrolled: matched configuration does not imply a controlled fixed model or
deterministic output from seed 42.

## Manual generation and budget

Run from the repository root with the local virtual environment and an already
working, authorized Copilot setup. The following Bash block explicitly sets seed,
language and output root. It checks all four destination IDs before any generation
and stops on failure. It does not execute during protocol preparation.

```bash
(
  set -euo pipefail
  repeat_id=001
  for scenario in missing_museum_register apprentices_mistake
  do
    for condition in off behavioral_v1
    do
      run_id="amp-${scenario}-r0-${condition}-${repeat_id}"
      if [ -e "outputs/conversations/runs/$run_id" ]; then
        echo "Existing run: $run_id; choose an unused repeat_id before generation." >&2
        exit 1
      fi
    done
  done

  git rev-parse HEAD
  git status --short
  for scenario in missing_museum_register apprentices_mistake
  do
    for condition in off behavioral_v1
    do
      PYTHONPATH=src .venv/bin/python -u scripts/run_conversation.py \
        --characters sherlock poirot layton \
        --scenario "$scenario" \
        --information-mode distributed \
        --evidence-rotation 0 \
        --trait-amplification "$condition" \
        --turn-count 6 \
        --prompt-variant dialogue_v3 \
        --provider copilot \
        --copilot-selection-mode fusion \
        --copilot-fusion-tier standard \
        --seed 42 \
        --output-language en \
        --output-root outputs \
        --run-id "amp-${scenario}-r0-${condition}-${repeat_id}"
    done
  done
)
```

Expected budget: **4 conversations × 6 turns = 24 conversation-generation
requests**, with no judge, translation, additional reasoning or evaluation calls.
This is the planned successful-turn budget, not a token, price or backend-call
guarantee. Record retries, failures and usage metadata; do not silently regenerate
an unfavorable run. If interrupted, preserve completed artifacts and the failure
record. Resume only missing planned cells after accounting for requests already
spent; do not rerun the entire block under a new repeat ID automatically. Any
extra attempts or replacement cells beyond the initial budget require a subsequent
operator decision. Never overwrite artifacts; use unused repeat identifiers for
explicitly authorized replacements and explain exclusions without outcome selection.

Each completed run should publish `run.json`, `messages.jsonl`, `transcript.md` at
`outputs/conversations/runs/<run-id>/`. Return all three files per cell, this
protocol's commit, generating Git revision, execution order/times and any failure
or provider-configuration deviations for later review. The schema does not record
a generating Git revision automatically; preserve it in the operator handoff.

## Provenance gate before semantic comparison

Use the existing
[saved reader](../src/multi_agent_personalities/artifacts/conversation_reader.py)
read-only. `load_saved_conversation(output_root=Path("outputs"), run_id=...)`
validates the run and equality of JSONL messages and returns an artifact-set
fingerprint covering all three files. It does not validate transcript rendering;
separately compare `transcript.md` with the existing
`_render_transcript(run)` from
`multi_agent_personalities.artifacts.conversation_writer`.
Do not rewrite files to make them match.

Record actual values for each run, not just a statement that configuration matched:

| Location / check | Required comparison |
|---|---|
| Run | ID, created time, `status=completed`, `turn_count=6`, six ordered messages, indexes 0–5, seed 42, canonical English content |
| `character_ids`, messages | Exact participant IDs and actual speaker sequence above, not just requested CLI order |
| `persona_sources` | Ordered source identity/path and raw-byte SHA-256 equal across conditions; enabled raw `persona_snapshot` must agree |
| `prompt_variant`, `prompt_template_sha256` | `dialogue_v3`, equal dialogue hashes and captured dialogue source path/content bytes |
| `scenario_provenance` | Scenario ID/version, `scenario_content_sha256`, complete `scenario_snapshot`, distributed mode, rotation 0, participants and actual `allocation` equal within pair |
| Scenario prompt sources | Same `scenario_context_version`, `information_policy_version`, `scenario_context_sha256` and context/policy snapshots; dialogue sources agree with run hash and enabled snapshots |
| `amplification_provenance` | Absent for A (condition property `off`); B has `condition=behavioral_v1`, expected mechanism, ordered character bindings, full validated `profile_snapshot`, `profile_content_sha256`, exact Persona captures and `amplification_template_sha256` |
| Amplification sources | B's captured dialogue sources equal A's; amplification source is the expected extra template, with no change to scenario source manifest/hash |
| Provider selection | `provider=copilot`, `model_selection.mode=fusion`, requested model `fusion`, tier `standard`; inspect `configured_model` for unexpected fixed-model selection |
| Per-turn generation and run attribution | Reported response model/raw labels, attribution status, usage events, retry count, finish reason; reconcile `observed_models`, aggregate `model`, `unattributed_turn_count` |
| Artifact integrity | Reader fingerprint, JSON/JSONL consistency and rendered transcript agreement; preserve all original artifacts |

Inspect saved source snapshots first. Current files are only a separate drift
check, not proof of historical generation inputs. Profile hashes cover canonical
validated content, including authorship; Persona hashes cover raw bytes; prompt
hashes use ordered length-framed paths/bytes. These hashes are not interchangeable.
See [integration provenance](trait_amplification_integration.md) and
[scenario provenance model](../src/multi_agent_personalities/models/scenario_run.py).
A's missing amplification metadata is expected; missing scenario/Persona/dialogue
provenance is not. Full enabled snapshots are operator-only.

Report unexpected differences explicitly. Invalid, incomplete or mismatched
controls preclude treating the cell as the intended matched comparison. Preserve
it and describe the limitation; do not repair metadata or substitute old runs.
Different response-model labels or unknown attribution must be shown as potential
confounds even when selection policy matches; identical labels still cannot prove
absence of internal Fusion routing. No additional generation is authorized by
this gate.

## Anchored qualitative rubric

Code messages and whole conversations manually, without an additional LLM judge,
automatic behavioral score or style neutralization. Use zero-based turn indexes.
For positive dimensions use the following anchors independently; never sum them
into a personality score:

| Rating | Anchor |
|---|---|
| N/O | No relevant opportunity in the supplied evidence/public history; explain why |
| 0 | Relevant opportunity exists but the behavior/contribution is absent |
| 1 | Weak, generic, perfunctory or only partly justified contribution |
| 2 | Clear, contextually justified contribution with a specific consequential detail |

N/O is not 0 and should not be averaged as 0. For a character-level dimension,
identify which of that character's two turns offered an opportunity, retain both
turn ratings, and write a conversation-level judgment rather than averaging them.
For failure dimensions use a separate severity code: **0** = none observed,
**1** = local/minor issue without changing the leading account or practical choice,
**2** = material unsupported claim or repeated problem affecting the explanation,
decision, evidence boundaries or interaction. These are descriptive reviewer
judgments, not validated measurements; record uncertainty and the rationale.

### Behavioral differentiation (H1–H2)

Apply positive anchors to each relevant behavior below for every character in
both conditions, including when another character exhibits the same behavior.

| Character focus | Observable behavior to examine |
|---|---|
| Holmes | Discriminating observation/deduction; tests of competing explanations; challenge to a consequential assumption; economical progress toward resolution |
| Poirot | Evidence-bounded psychological interpretations of human actions; neglected facts/inconsistencies; precise consequential questions; supported conclusions or revision of a view actually held |
| Layton | Curiosity converted into concrete examination; collaborative discovery and credit; practical consequences/ordinary alternatives; constructive guidance and proportionate assistance |

A rating of 2 means the behavior occurred clearly, not that it identifies a
character. Separately label the interpretation **generic**, **plausible distinctive
emphasis**, or **ambiguous**, with a reason based on comparisons across all three
characters and both conditions. Do not call a behavior distinctive because its
profile names it. A useful box inspection can be generic good reasoning for any
character. Examine the purpose, selected detail, framing and uptake, including
counterexamples to the expected character association. Prioritize whether Holmes
and Layton still make interchangeable contributions and whether Poirot contributes
substantive priorities beyond French mannerisms.

### Conversation quality (H2–H3)

Rate new evidence contribution, integration of earlier contributions, meaningful
questions, responses to others, justified corrections, progression after first-cycle
disclosure and naturalness separately with positive anchors. A useful question
must address an unresolved consequential gap; an answerable question to another
agent should be assessed for actual uptake when a later turn is available. A
question to an absent witness is a proposed inquiry, not a completed interaction.
Naturalness 2 requires relevant, responsive exchanges without conspicuous scripting;
1 indicates polite but formulaic acknowledgment; 0 indicates disconnected or
contrived interaction despite an opportunity. Do not reward question or disagreement
counts themselves. Justified agreement can be excellent integration.

Record redundant re-summary/repeated plans with failure severity and cite the
earlier turn repeated. Separate initial disclosure (0–2) from later progression
(3–5). A concise acknowledgment of exhausted evidence can be appropriate; a forced
novelty or invented action is not improvement. Static scenarios offer no incoming
answers or new observations, so lack of new discoveries is not itself a failure.

### Reasoning and evidence quality (H4)

Use positive anchors for leading-explanation correctness, evidence integration and
calibrated uncertainty. For correctness: 0 = unsupported/wrong leading account;
1 = plausible but materially incomplete or under-integrated account; 2 =
best-supported account with its consequential constraints and open uncertainties.
Assess both the evolving turns against information then available and the final
conversation against all disclosed information. Do not penalize an early speaker
for lacking another agent's private package.

Record each unsupported factual claim, invented observation, misattribution,
proposed/completed-action confusion, unsupported psychological interpretation and
conversational ownership error using failure severity. Check whether a claimed
revision belongs to that speaker's actual earlier view. Map issues to public
fact/package ID and prior disclosure turn. A plausible inference is not a recorded
observation; a candidate explanation mentioned publicly is not proof of private
evidence leakage. Do not penalize justified agreement, and do not treat the authored
answer key as a unique ethical verdict.

### Linguistic differentiation and artificial conflict (H5)

Record catchphrases and repeated expressions (including but not limited to
Poirot's `Eh bien` and `mon ami`), verbal mannerisms, recurring openings/closings,
formulaic summary structures and total message length. Count literal case-insensitive
occurrences and messages containing each expression; preserve original excerpts.
Report characters including whitespace and whitespace-split words per message,
with per-character totals/ranges for the two messages. These are descriptive length
measures, not tokens or efficiency estimates. Note new recurring expressions in
either condition without selectively counting only the amplified condition.

Use failure severity for exaggerated stereotypes, contrived disagreement, invented
opposition and needless questioning. State whether stronger surface markers explain
an apparent difference; neither their absence nor their presence proves behavioral
recognizability. Do not remove wording or implement style-neutralized trials.

## Observation records and comparison procedure

For each message record: run ID, condition, scenario, message ID, turn index,
speaker, available package/prior public disclosures, rubric dimension, opportunity
and rationale, exact short passage, observation, rating/severity, interpretation
and alternative explanation. Every positive or negative claim needs a passage;
an absence claim needs the relevant turn range and the opportunity it lacked.
Keep observations separate from interpretations and include ambiguous cases.

For each conversation record: leading explanation and confidence at the end,
evidence disclosed/integrated/omitted, meaningful interaction and uptake,
first-/second-cycle progression, repetition links, evidence errors, linguistic
counts and character overlaps. Preserve N/O values and descriptive counts with
denominators; no composite personality score or inferential significance test.

After the provenance gate, code A and B independently under this committed rubric,
then compare each scenario pair separately. Read both cycles and all characters,
not only favorable passages. Compare the same speaker/turn position while tracking
any changed public history. Include representative short excerpts for improvements,
unchanged behavior, deterioration and disconfirming cases, with source/message IDs.
For each H1–H5 give a pair-level judgment: consistent with, mixed, contrary to, or
not assessable from these observations. Then discuss agreement or disagreement
between the two scenarios without pooling dependent turns as independent samples.

Explicitly consider these alternatives:

- Package ownership can dictate topic and apparent expertise. In rotation 0,
  Holmes always introduces A, Poirot B and Layton C; B and C have later access to
  earlier disclosures. Identity, position and evidence content remain confounded.
- Later replies depend on earlier stochastic output. A changed turn need not
  reflect a stable character preference or amplification alone.
- Common amplification safeguards may reduce repetition or ownership errors for
  everyone without increasing character differentiation. There is no common-text-only
  control separating them from character-specific tendencies.
- Provider variability, changing routing, expectations from profiles and non-blind
  reviewer knowledge can explain apparent differences. There is no independent
  adjudicator or blinded recognition test in this task.

## Scenario evidence reference and historical boundary

Use the saved public scenario snapshots plus the existing separate
[museum ground truth](../configs/conversation/scenarios/ground_truth/missing_museum_register_v1.yaml)
and [apprentice ground truth](../configs/conversation/scenarios/ground_truth/apprentices_mistake_v1.yaml).
Record ground-truth version and raw file SHA-256 at analysis; report any change
from the protocol checkout rather than silently using a revised key.

Museum: protective relocation and ambiguous DS routing best explain the record;
R7 probably contains the register at Digitisation Studio, shelf 4. The sealed
contents remain unverified. Distinguish the exit photograph at 16:55 from the
Studio receipt at 17:10; DS ambiguity does not make the receipt's named destination
ambiguous. Absence of a ledger entry is not proof of impossible movement or theft.

Apprentice: combined failure is best supported: 30 C setpoint/display, independent
58 C reading near the dial, reproduced fault, prior maintenance warning,
instruction/training gaps and deficient safeguards. Do not erase the specific
58 C observation with overly broad uncertainty; it does not establish a complete
time-resolved temperature at the object or exact causal shares. No substitute
check recorded is distinct from independently proving no check occurred.
Proportionate safeguards and a hearing are supported; blame and disciplinary
severity remain judgments. Proposed inspection, interview or repair is unperformed.

The [Distributed Information findings](distributed_information_results.md),
[profile design](trait_amplification_profiles.md),
[runtime mechanism](trait_amplification_runtime.md) and
[integration](trait_amplification_integration.md) motivate this protocol.
Historical runs were inspected only for infrastructure/provenance context.
They are not fresh controls or amplification results.

The existing [English recognition protocol](benchmark_three_personas_v1.md),
[import pipeline](three_persona_benchmark_data_pipeline.md) and bilingual benchmark
predate amplification. The latest bilingual exploratory results supplied for this
task are four completed participants, 24 responses, 12 correct (50%): Holmes 4/8,
Poirot 5/8, Layton 3/8, chance 1/3, and no participant eligible for the primary
unexposed-and-familiar analysis. These motivate the question but cannot measure
amplification effects. Do not modify/pool/extend frozen approvals. The current
English importer rejects amplified runs, scenario extensions and Fusion routing;
the bilingual benchmark derives from the frozen source package. A future blind
comparison must independently evaluate both conditions with controls for superficial
language markers; it is not implemented here.

## Limitations, decisions and next stage

Four conversations give only one realization per scenario/condition and two turns
per character in each conversation. The 24 dependent messages are not independent
replications. Speaker order and ownership are fixed, execution is baseline-first,
scenarios are static and small with supplied candidate explanations, and judgments
are non-blind. Layton's curated summary-based evidence differs from the literary
corpora. English-only generation cannot establish bilingual transfer or four-character
recognizability. Fusion and seed 42 do not guarantee reproducibility. Prompt overhead
is material: the existing mechanism adds 3,470/3,568/3,611 characters per Holmes/Poirot/
Layton turn; this comparison does not isolate length from behavioral instructions.
No token cost, efficiency, causal effect size or formal personality measurement follows.

After actual artifacts are supplied, recommend one provisional outcome with explicit
pair-level support and negative findings:

| Outcome | Decision basis |
|---|---|
| Retain | Promising observable differentiation without material reasoning/evidence degradation |
| Refine | Promising but inconsistent behavior, excess repetition/verbosity or instruction conflicts |
| Simplify | Material prompt overhead with no meaningful observed benefit |
| Disable | Observed adverse effects outweigh benefits, especially material evidence degradation |
| Insufficient evidence | Missing/invalid controls, ambiguous attribution, inconsistent observations or too few relevant opportunities |

Use materiality judgments from cited errors, not an arbitrary score threshold. A
single useful behavior does not establish a general benefit; a material new error
must be discussed even if other dimensions improve. Recommendation remains provisional
with this sample. Insufficient evidence does not authorize an expanded matrix.
Additional rotations, counterbalanced order, shared conditions, independent repetitions
or replacement generation require a subsequent experimental decision.

The immediate deliverable ends at the protocol commit. Once the operator supplies
four completed artifact sets, create `docs/trait_amplification_results.md` with actual
configuration, run IDs/provenance, independent matched comparisons, behavioral,
conversation/evidence-quality and negative findings, limitations and recommendations.
Commit it separately as `docs(evaluation): document trait amplification findings`.
Do not create fabricated results now. Do not proceed to Dynamic Scenarios, Dialogue V4,
new profiles, automatic scoring, paid judges or new recognition infrastructure.

## Offline preparation verification

At the protocol checkpoint, the CLI `--help` and `--list-scenarios` executed offline;
both scenario IDs resolve to version 1. All four full argument combinations were
parsed and dispatched through `cli.conversation.main()` with `run_conversation`
replaced by a local stub, verifying the generation options without constructing a
provider, generating messages or writing artifacts. All four planned IDs were
unused locally at preparation time; the execution block checks again. Actual
provider access is not established by this check.

All three behavioral profiles loaded and validated against their exact Persona
source bytes. Scenario fingerprints matched the existing documented values:
museum `f024d22d906c0821e2736ddd3443c90293509b088c57d8e514f024659f148439`,
apprentice `e9132263f8fa5ec5d05c7b3c295d38a27bff59bd82dfc69969bf1c557721e4d4`.
Profile and amplification-template fingerprints matched the Task 2 documentation.
The saved reader validated the historical `museum-distributed-001` and
`apprentice-distributed-001` records; both were completed, unamplified seed-42
Fusion Standard runs with the expected order, dialogue/context hashes and zero
unattributed turns. This is infrastructure verification, not a new outcome analysis.

Check the generation Bash block with `bash -n` (syntax only), verify
`git diff --check`, and review the documentation-only diff before committing.
No runtime code, experimental inputs or historical benchmark artifacts change.
