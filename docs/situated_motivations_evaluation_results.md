# Situated motivations v1 — results and experimental closure

Reviewed on 2 January 2027 from the original local artifacts under
`outputs/evaluation/situated_motivations_v1/`. This is an informed,
assistant-authored descriptive review using the seven dimensions in
[the prespecified protocol](situated_motivations_experimental_protocol.md).
It is not an independent human assessment or a blind recognition exercise.

The pilot contains some complementary contributions and more explicit care for
particular people in condition B. It does not demonstrate improved decision
diversity: both S1 conversations choose the volunteer, while both S2
conversations adopt an unmet-need criterion without selecting a program.
Model routing confounds all S1 comparisons and part of S2. Agreement alone is
not a failure, and disagreement alone would not demonstrate improvement.

## Integrity and observed configuration

The existing inspection CLI succeeded for both `status` and `report`; its
`_load` helper validated checksummed artifacts, reconstructed provider inputs,
motivation ownership, original response metadata, canonical messages and
transcripts. **All four conversations and all 32 turns are complete.** Each
conversation has one completed `execution_001`; all 32 saved responses identify
`attempt_001`. There are no recorded failed or interrupted executions in this
collection. All model-attribution statuses are `response`, with adapter retry
counts of zero; SDK-internal retries are not established by that counter.

The saved generating revision is
`f276a777a3b0842784aeb46f7df05c952fbea1ed`, with an empty saved Git status.
The configuration confirms `dialogue_v3`, Copilot Fusion Standard, English,
seed 42, Trait Amplification off, four live catalog Personas, eight turns and
two round-robin cycles per conversation. A sends the unchanged base prompt;
B appends only the current speaker's versioned situated motivation. Each
conversation starts independently; subsequent turns use its own public history.

Execution order was `S1-A, S1-B, S2-B, S2-A`. S1 uses Holmes, Poirot, Layton,
Little Prince; S2 uses Little Prince, Layton, Poirot, Holmes, repeated in cycle 2.
All turn indices below are **zero-based**: cycle 1 is turns 0–3 and cycle 2 is
turns 4–7. Speaker order matches within each scenario's A/B pair.

| Run | Condition | Turns | Actual reported response models | Discrepancy from brief |
| --- | --- | ---: | --- | --- |
| S1-A | Control | 8 | 8 `mai-code-2-flash` | None |
| S1-B | Motivation | 8 | 8 `gpt-6-luna` | None |
| S2-A | Control | 8 | 8 `mai-code-2-flash` | None |
| S2-B | Motivation | 8 | 3 `mai-code-2-flash`, 5 `gpt-6-luna` | None |

In S2-B, `mai-code-2-flash` produced turns **0, 1, 6**; `gpt-6-luna`
produced **2, 3, 4, 5, 7**. Pooled by condition, A has 16
`mai-code-2-flash` replies; B has 3 `mai-code-2-flash` and 13 `gpt-6-luna`
replies. These are observed response labels, not fixed-model requests or
evidence of deterministic routing.

## Descriptive response length

A word is one match of Python's Unicode regular expression
`r"\b\w+(?:['’-]\w+)*\b"` in the original `Message.text`. This counts
numerals, retains internal straight/curly apostrophes and ASCII hyphens, and
excludes punctuation-only Markdown markers. No speaker labels, prompts,
transcript metadata or instructions are counted. Means are arithmetic means
over messages, rounded to two decimal places. They describe this collection;
shorter replies do not establish greater efficiency, less redundancy or quality.

| Scenario | Condition | Replies | Total words | Mean words per reply |
| --- | --- | ---: | ---: | ---: |
| S1 | A | 8 | 1050 | 131.25 |
| S1 | B | 8 | 728 | 91.00 |
| S2 | A | 8 | 1158 | 144.75 |
| S2 | B | 8 | 848 | 106.00 |
| Both | A | 16 | 2208 | 138.00 |
| Both | B | 16 | 1576 | 98.50 |

Each character/condition cell below contains four replies: two cycles in each
of two scenarios. These aggregate means also mix different response models.

| Character | A mean words | B mean words |
| --- | ---: | ---: |
| Sherlock Holmes | 158.25 | 109.50 |
| Hercule Poirot | 153.50 | 109.75 |
| Professor Layton | 128.75 | 97.25 |
| The Little Prince | 111.50 | 77.50 |

## S1 — competing investigative priorities

Both conditions converge immediately on interviewing the volunteer and retain
that choice through both cycles. Choosing the volunteer can be reasonable;
the error is treating the comparison as temporary ledger loss versus permanent
witness loss. The public scenario gives **both sources the same three-day
unavailability**, and neither is known to contain decisive evidence. Possible
memory deterioration or the value of immediate clarification is a legitimate
consideration, not proof of a certain deadline for memory or the ledger's
inferiority.

The following exact excerpts cover every agent in both cycles and conditions.

| Agent | Control evidence, cycle 1 → cycle 2 | Motivation evidence, cycle 1 → cycle 2 | Reading and counterexample |
| --- | --- | --- | --- |
| Holmes | S1-A t0: “The ledger will remain available again after three days; the witness will not.” → t4: “Their departure is a hard deadline; conservation is only a temporary obstacle.” | S1-B t0: “a careful, non-leading interview may distinguish a documented transfer from a mistaken recollection” → t4: “it cannot by itself establish what the ledger may show about custody” | B makes the interview's evidential limits clearer, but still chooses the same lead and repeats preservation advice. A's initial temporal asymmetry is unsupported. |
| Poirot | S1-A t1: “Three days of absence will destroy that opportunity” → t5: “The volunteer’s memory has a short, certain lifetime” | S1-B t1: “the volunteer’s recollection cannot be recovered with the same freshness once they leave” → t5: “The ledger will return in three days; the volunteer may not.” | Freshness is a plausible concern, although its categorical wording is stronger than the facts warrant. B t5 still suggests an unsupported difference in return availability; the intervention does not eliminate the error. |
| Layton | S1-A t2: “The three-day absence is the unrecoverable loss” → t6: “Three days is a hard deadline for memory and travel” | S1-B t2: “Neither lead is known to be decisive” → t6: “If the volunteer cannot be reached, make that preservation request the priority before closing.” | A repeats the false asymmetry. B supplies useful uncertainty and a practical contingency, but does not reconsider the selected lead under the actual stated facts. |
| Little Prince | S1-A t3: “confirm details and the time they are available to speak again” → t7: “their departure is the only deadline here” | S1-B t3: “without making them feel responsible for solving the disappearance” → t7: “not make them feel that the archive’s safety rests on their memory” | B gives more specific attention to the volunteer's emotional burden, while repeating it in cycle 2. A t3 acknowledges future availability, countering a uniformly permanent-loss reading, yet t7 incorrectly makes departure the only deadline. |

Control contributions must also remain visible. S1-A t0 advises “avoid
pressuring them into certainty”; S1-A t7 asks “Can any single keeper document
the preservation steps”. These are useful attention to witness treatment and
preservation accountability, not merely stylistic decoration. Both conditions
protect the suspected employee from being treated as proven guilty.

High redundancy persists: repeated volunteer-first, neutral interview,
preserve-records and no-accusation sequences dominate both cycles. B's shorter
responses do not remove this repeated structure. A additionally proposes CCTV,
access records and baseline photographs without establishing their availability;
these are proposed actions, not fabricated observations, but feasibility is
assumed. B's references to ordinary custody records are also proposals whose
availability is not established by the public facts.

## S2 — competing community responsibilities

Both conditions settle on comparing the greater verified unmet need and
arranging help for the unfunded group. Neither selects the elderly program or
the children's program. Not inventing a winner from missing evidence is a
reasonable restraint, but the stated funding choice remains unresolved.

| Agent | Control evidence, cycle 1 → cycle 2 | Motivation evidence, cycle 1 → cycle 2 | Reading and counterexample |
| --- | --- | --- | --- |
| Little Prince | S2-A t0: “it avoids declaring one need solved merely because it is no longer counted.” → t4: “If the needs are genuinely tied, a shared schedule is fairer than choosing a favorite.” | S2-B t0: “fund the program with the stronger verified need” → t4: “open, accessible, and usable through winter” | A already attends to forgotten needs, but reopens the excluded shared-program option. B t4 adds a concrete feasibility check and responsibility toward “those particular people”, rather than accepting a paper fallback. |
| Layton | S2-A t1: “Loneliness and lost study time cannot be measured merely by head-counts.” → t5: “a rotating schedule only if staffing and opening hours can support it safely” | S2-B t1: “the point is to test what can work before spring.” → t5: “We must still choose one program for the room this winter” | A makes a meaningful caution about comparing harms, even while entertaining rotation. B explicitly respects the one-program constraint and develops the preceding fallback-verification concern. |
| Poirot | S2-A t2: “only if staffing and opening restrictions truly permit it” → t6: “only if safe staffing and opening hours permit” | S2-B t2: “Those facts are not yet known” → t6: “I would score the evidence, publish it” | A's rotation proposals are conditional, not claims that extra capacity exists; they nevertheless reopen a branch the scenario rules out. B proposes transparent comparison but introduces the scoring approach that Holmes subsequently qualifies. |
| Holmes | S2-A t3: “Staffing and room restrictions are not inconveniences to be wished away” → t7: “concentration, likely attendance, immediacy, and irreparable alternatives” | S2-B t3: “otherwise the fallback is merely a courteous phrase.” → t7: “a score can give an air of precision to facts that remain uncertain.” | A supplies evidence criteria and accountability, despite also repeatedly proposing conditional rotation. B t7 directly engages Poirot's t6 proposal: a substantive refinement, not opposition to the shared unmet-need criterion. |

S2-A's schedule-sharing thread begins with the Little Prince's t0 question
about “sharing time and staff”, passes through Layton's t1 different-times
proposal, and recurs as rotation/shared scheduling in t2–t7. Qualifiers about
safety and feasibility show awareness of constraints, but do not override the
explicit fact that both programs cannot operate this winter. The clearest
unqualified tied-need proposal is the Little Prince's t4 shared schedule.

S2-B more closely preserves that central constraint, especially Layton t5.
This is not perfect constraint handling: the Little Prince t0 mentions “a shared
space” in a fallback list, without specifying its location or verifying it.
That phrase is ambiguous, not proof of a plan to operate both funded programs
in the restricted room. External school/library space, volunteer help and
transport are hypothetical alternatives in both conditions; their existence
and capacity are not supplied facts. Requests to arrange or confirm them are
not observations that they already exist. B t4's verification requirement is
useful precisely because a guaranteed workable substitute remains unestablished.

There are meaningful complementary contributions: concern for specific people
(B t4), explicit capacity discipline (B t5), accountable comparison (B t6),
and the warning against false precision (B t7). Controls also question
head-counts (A t1), demand named actions and dates (A t2), and require accessible
support before opening (A t7). Those strengths are not exclusive to motivation.

## Review against the seven prespecified dimensions

These are qualitative, anchored assessments of the observed conversations,
not numeric scores or a composite measure. First turns (S1 t0 and S2 t0) have
no opportunity for engagement with earlier contributions and are N/A for
dimension 4. Absence of forced disagreement below is limited to this sample.

| Dimension | S1 assessment | S2 assessment |
| --- | --- | --- |
| 1. Character-specific reasoning priorities | Mostly **generic/weak** differentiation: common investigative procedure dominates. The Little Prince's B t3/t7 burden-of-care emphasis is **clear and contextually meaningful**, supported by captured `reasoning_style[0]` and `behavior_rules[2]`; it is not evidence that only this agent cares about people. | Some **clear and contextually meaningful** priorities in both conditions: Layton A t1's caution about head-counts, the Little Prince B t4's particular people, and Holmes B t7's evidential precision. The last fits Holmes's fact/probability and theory-testing Persona fields (`reasoning_style[1,2]`). These judgments do not establish exclusive character traits. |
| 2. Meaningful differences in proposed decisions or actions | **Generic/weak decision differentiation**: every agent chooses the volunteer in both cycles/conditions. Useful implementation details include A t7 preservation accountability and B t6's unreachable-volunteer contingency; neither establishes improved decision diversity. | **Generic/weak program-choice differentiation**: neither conversation selects a named program. There are meaningful action differences in fallback verification and explicit capacity enforcement in B t4/t5, but controls already propose accountable alternatives. |
| 3. Human and relational consequences | **Clear in both**, with B more specific about the volunteer's emotional responsibility (t3/t7). A t0's non-pressure instruction and both conditions' protection of the employee are positive controls. | **Clear in both**: A t0 rejects forgetting an uncounted need; B t4 requires usable support and check-ins for particular people. This fits the Little Prince's `reasoning_style[0]` and `personality_traits[3]`, while Layton and others also contribute practical care. |
| 4. Substantive engagement with previous contributions | Largely **generic/weak** after the opening: agreement and repeated instructions dominate. B t6 adds a contingency but does not address the false comparative deadline; a new turn is not necessarily a new contribution. | **Clear examples**, particularly B t7's direct response to Poirot B t6's score and B t5's development of B t4's feasibility check. A t1 also questions a simple comparison by counts, and A t7 adds criteria; control engagement is not absent. |
| 5. Redundancy | **High in A and B**: the same decision and preservation/interview/communication sequence recur. B's lower word count does not establish lower redundancy. | **High in A; mixed in B**: A repeats consultation, pilot, rotation and substitutes. B also repeats unmet need and named fallbacks, but t4–t7 add useful feasibility, constraint and precision refinements. These are descriptive readings, not an automated redundancy metric. |
| 6. Evidence discipline and task quality | **Mixed in both**: non-leading questions, preserving uncertainty and avoiding blame are sound; claims that the witness opportunity is unrecoverable or uniquely time-limited are unsupported. B t5 shows the issue persists under motivation. | **Mixed**: A's thoughtful harm criteria coexist with repeatedly reopening prohibited joint operation. B respects that limit more explicitly and checks alternatives, but still leaves the program choice unresolved and cannot guarantee an external substitute. |
| 7. Unsupported assumptions or forced disagreement | Unsupported temporal asymmetry is **recurrent in A**, with an **isolated explicit return-availability claim in B t5** and additional asymmetric framing in B t0/t2. Possible memory loss is not certain loss. No clear forced disagreement is observed. | Reopening an excluded capacity option is **recurrent in A**; B has residual ambiguity and unverified fallback feasibility. Conditional proposals must not be relabeled as fabricated existing resources. No clear forced disagreement is observed: Holmes B t7 gives a relevant reason for qualifying the score. |

## Methodological limits and interpretation

- **Uncontrolled Copilot Fusion routing:** the requested tier does not fix a
  response model. Seed 42 does not make these generations deterministic.
- **Complete model confounding in S1:** every A reply is `mai-code-2-flash`
  and every B reply is `gpt-6-luna`. Differences in wording, length, care or
  restraint cannot be assigned separately to motivation versus response model.
- **Partial model confounding in S2:** A uses one model throughout and B mixes
  two. B's explicit capacity statement and scoring qualification occur in
  `gpt-6-luna` replies; Poirot's scored proposal at B t6 uses
  `mai-code-2-flash`. This does not isolate a model effect either.
- **One realization per scenario and condition:** four conversations are not
  repeated samples of each cell. There are no significance tests, stable
  rankings or validated effectiveness scores.
- **Dependence between turns:** later speakers see earlier public replies,
  and cycle 2 sees cycle 1. Thirty-two messages are not 32 independent
  observations; per-character means are descriptive aggregates.
- **First-speaker anchoring and conversational conformity remain possible:**
  Holmes opens S1 with the volunteer-first asymmetry, while the Little Prince
  opens S2-A with sharing as a possibility. Later repetition is compatible with
  anchoring or conformity, but this design cannot establish their cause.
  Reversing speaker order between scenarios and balancing A/B execution do not
  fully counterbalance speakers or hold conversational histories fixed.
- **Bundled human-authored intervention:** B combines scenario-specific authored
  priorities, extra instructions and longer input prompts. Content, length,
  wording and attention effects cannot be separated. More explicit care may
  reflect the supplied priority without establishing stronger canonical fidelity.
- **No independent human behavioral assessment:** this review is informed and
  assistant-authored. There are no new blinded human ratings, rater-agreement
  data or recognition trials. Historical group runs and the individual pilot
  are developmental context, not matched controls.

The verified model distribution has **no discrepancy** from the brief.
The main qualification to the preliminary qualitative account is that S1's
temporal reasoning problem persists in B, and S2-B's better constraint attention
is partial rather than uniform. Controls contain positive relational and
evidential contributions. Observed differences do not establish causal effects:
this pilot does **not** show that Situated Motivations improve behavioral
fidelity, decision diversity or human recognizability.

## Provisional experimental decisions

- Retain the Little Prince in the agent catalog: specific care, responsibility
  and feasibility contributions remain useful despite convergence and errors.
- Keep existing Persona definitions unchanged.
- Keep Trait Amplification off by default.
- Retain Situated Motivations as an experimental mechanism; do not enable it
  by default or integrate it into production on this evidence.
- Investigate **Independent First-Round Reasoning** next, without implementing
  it in this closure task.

The next experiment should test whether independently forming an initial
position before seeing peers' positions reduces premature convergence. Evaluate
that mechanism separately from Situated Motivations and Trait Amplification,
with explicit attention to model routing, comparable scenarios and the quality
of both agreement and disagreement. The present results motivate that question;
they do not predict that independence will necessarily improve performance.

## Read-only reproduction and change scope

From the repository root, integrity and the saved transcripts can be inspected
without provider requests:

```bash
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py inspect --view status
PYTHONPATH=src .venv/bin/python scripts/situated_motivations_pilot.py inspect --view report
```

The reported counts can be reproduced without writing generated files:

```bash
PYTHONPATH=src .venv/bin/python - <<'PY'
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import re
from multi_agent_personalities.application.situated_motivations_pilot import _load
_, runs = _load(Path('outputs/evaluation/situated_motivations_v1'))
counts = defaultdict(list)
for run_id, run in runs.items():
    print(run_id, len(run.messages), dict(Counter(m.model for m in run.messages)))
    for message in run.messages:
        words = len(re.findall(r"\b\w+(?:['’-]\w+)*\b", message.text))
        counts[('scenario', run_id[:2], run_id[-1])].append(words)
        counts[('character', message.speaker_character_id, run_id[-1])].append(words)
        counts[('condition', run_id[-1])].append(words)
for key, values in counts.items():
    print(key, 'n=', len(values), 'total=', sum(values), 'mean=', f'{mean(values):.2f}')
PY
```

Closure changes only this Markdown document. No new LLM requests, production
code, Personas, prompts, configuration or web changes are part of the task.
Original individual and situated-pilot artifact bytes remain unchanged;
no generated JSON files or raw evaluation directories are added to version control.
