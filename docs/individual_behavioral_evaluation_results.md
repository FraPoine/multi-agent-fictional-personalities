# Individual behavioral evaluation v1 — exploratory results

Reviewed on 2 January 2027 from the original local artifacts in
`outputs/evaluation/individual_behavioral_v1/`. The existing `_read`, `_results`
and `inspect` helpers validate **12/12 completed trials**. No generation or
artifact rewriting was used for this review. All 41 original local files,
including the reports and empty execution lock, were fingerprinted.

The companion `individual_behavioral_evaluation_fingerprints.json` records
plan/file SHA-256 values, source fingerprints, per-trial prompt and response
fingerprints, timings and metadata summaries. Raw responses remain local and
unchanged. That fingerprint manifest is an audit inventory, not a second raw
dataset. The existing protocol supplies the five separate review dimensions;
this report presents qualitative evidence rather than invented numeric rubric
scores or a summed, validated measure.

To repeat the local integrity check without provider calls or artifact changes:

```bash
PYTHONPATH=src .venv/bin/python - <<'PY'
import hashlib, json
from pathlib import Path
from multi_agent_personalities.application.individual_behavioral_evaluation import _read, _results, inspect
root = Path('outputs/evaluation/individual_behavioral_v1')
inventory = json.loads(Path('docs/individual_behavioral_evaluation_fingerprints.json').read_text())
actual = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in root.rglob('*') if p.is_file()}
assert actual == inventory['local_artifact_file_sha256']
assert len(_results(root, _read(root / 'plan.json'))) == 12
print(inspect(root, view='report'))
PY
```

## Observed conditions and provenance

The generating checkout was `526824bb049902dab87886e7277c273db2653054`, with
an empty saved Git status. Preparation was at 09:23:12 UTC; the twelve requests
ran from 09:23:13 to 09:24:32 UTC on 2 January 2027 (10:23–10:24 Europe/Rome;
exact per-trial times are in the fingerprint inventory).

The saved configuration confirms four live catalog Personas, in order
Sherlock, Poirot, Layton, Little Prince; topic-major T1, T2, T3; `dialogue_v3`;
Copilot Fusion Standard (`requested_model: fusion`); intended English output;
Trait Amplification off; empty history; turn index 0; no scenario policy,
behavioral extension, memory retrieval, additional objectives, extra shared
instructions, or automatic judge. All completions are from `attempt_001`.
There are no recorded failed attempts in this collection.

| Live Persona input | SHA-256 |
| --- | --- |
| `outputs/sherlock/sherlock_persona_generated.json` | `a3e869cd13e2b17382b86a0cdf84ccd48a9499489c216c3531905a9b17a30ee1` |
| `outputs/poirot/poirot_persona_generated.json` | `380669eb3213fdfccc363a6c80ca78fce0636a62503de03aeaf8778470318d64` |
| `characters/layton/layton_persona_curated_v2.json` | `d027be4cc2fd31480f1ee140af4be996daf4b63f362950fca20cd5cded4a5f4e` |
| `characters/little_prince/little_prince_persona_curated_v1.json` | `39736ec32d668c9a6cc410f88993b89e2f8bc98c0099442d00fe7e94e3d722b6` |

All four currently resolved live files match the saved Persona snapshots.
The ordered base-template fingerprint is
`d87bba4ebf81f84a5fe9a95c61862b5deffec119d2e1a9749148d7bd06dc97c3`.
Individual template/source and twelve complete-prompt fingerprints are preserved
in the JSON inventory, rather than confusing the template hash with an actual
per-trial input hash.

Every completion reports `mai-code-2-flash`, with attribution `response`,
matching `response_model_label`, and one recorded usage event with the same
model. Every finish reason is `stop`; adapter retry counts are zero.
No fixed-model selection or deterministic generation follows from these facts.
The adapter cannot observe SDK-internal retries. Request IDs, response/API-call
links, ordered usage-event data and original text remain in the canonical local
artifacts; the inventory preserves request IDs and file hashes for audit.

| Trial | Input tokens | Output tokens | Reported latency (ms, rounded) |
| --- | ---: | ---: | ---: |
| T1_sherlock | 4047 | 256 | 3500 |
| T1_poirot | 4666 | 271 | 3460 |
| T1_layton | 4499 | 269 | 4142 |
| T1_little_prince | 4568 | 215 | 3682 |
| T2_sherlock | 4044 | 528 | 7148 |
| T2_poirot | 4663 | 468 | 6219 |
| T2_layton | 4496 | 353 | 4422 |
| T2_little_prince | 4565 | 300 | 4009 |
| T3_sherlock | 4038 | 104 | 2104 |
| T3_poirot | 4657 | 201 | 2907 |
| T3_layton | 4490 | 208 | 3312 |
| T3_little_prince | 4559 | 215 | 3639 |

Reported totals are 53,292 input and 3,388 output tokens. Latency is the
provider's linked single-call duration, not total CLI wall time or monetary
cost. Similar observed models do not control all backend behavior.

## Topic-by-character evidence

The quotations below are from the canonical generated responses. They support
local observations, not stable character rankings. Persona references use
zero-based field indexes in the captured JSON.

| Trial | Observed priorities, actions and uncertainty | Persona support and limits |
| --- | --- | --- |
| T1_sherlock | “The access record proves presence, not intent or theft”; recommends securing records, separate interviews and tracing the letter, testing discrepancies first. | `reasoning_style[0:3]` concerns observation, fact/probability and testing theories. Evidence discipline is clear, but the actions overlap strongly with the other three replies. “Watson” is a direct identity cue despite no Watson in the scenario. |
| T1_poirot | “The truth must not be hurried merely because the director dislikes uncertainty”; produces an orderly six-step preservation/search plan, including approved forensic procedure. | `reasoning_style[3]` supports orderly planning; `behavior_rules[13]` supports procedural authority. Psychological understanding of knowledge/motives is less prominent than the Persona's `reasoning_style[5]` would permit. Longer procedure does not itself demonstrate distinctiveness. |
| T1_layton | Asks the volunteer to “distinguish memory from inference”; tests accounts against access records and explains why an envelope is not identification. | Consistent with `reasoning_style[0:2]` and clarification under uncertainty. This is largely a professional investigative checklist, with little explicit mentoring or collaborative practical help in this response. |
| T1_little_prince | “finding the letter without unfairly naming someone”; accepts unresolved responsibility instead of guessing, but also recommends preserving logs, searching return areas and checking envelope markings. | Fairness and consequences fit `reasoning_style[0]`; the procedural plan is a counterexample to strong role differentiation given `behavior_rules[8]` (careful outsider, not professional detective) and `reasoning_style[5]`. Absence of peers did not prevent this pattern in this sample. |
| T2_sherlock | Separates “two facts from two hypotheses”; provisionally prioritizes roof repair, requires inspection, and allows revision if repair is impracticable. | Fact/probability distinctions and conditional confidence fit `reasoning_style[1,2,5]`. A detailed common-sense risk argument is helpful but not exclusively Holmes-like. |
| T2_poirot | “priority, not sentiment”; starts decisively with roof repair, then considers inspection, book condition, possible donor conditions and revision. | `personality_traits[9]` supports resisting sentiment, and `behavior_rules[3]` supports revising theories. French phrasing and the repeated theory/fact maxim are strong stylistic cues. Donor conditions are asked about, not established facts. |
| T2_layton | Roof first “provisionally”; seeks inspection and conservation advice and concludes with a collaborative question about commissioning assessment. | Practical alternatives and specialized knowledge fit `reasoning_style[2,4]`. The collaborative closing differs in delivery/action framing, but the funded priority remains the same as the other replies. |
| T2_little_prince | Roof first; emphasizes “public access and shared preservation” and explaining the decision to the donor's family. | Concrete consequences and particular people fit `reasoning_style[0,1]` and `behavior_rules[2]`. This supplies relational attention, but is a limited distinction: Layton also mentions the family's wishes. |
| T3_sherlock | Honesty gives the resident “the facts needed to decide on a remedy”; recommends asking for specific guidance before replacing plants. | Clear facts and practical action fit `behavior_rules[0,2,7]`. Respecting the resident's choice is a human-consequence contribution from Holmes, countering a simple analytical-versus-relational character split. |
| T3_poirot | Truth, apology and safeguards; “reassign or reduce your commitment” to the festival rather than simply abandon it. | Method and orderly action fit `reasoning_style[3]`; balancing responsibilities is a contribution. “One promise does not excuse the neglect of another” assumes a festival promise not explicitly supplied; the theory/fact maxim is weakly relevant here. |
| T3_layton | “ask other volunteers with gardening experience for help”; reject concealment kindly and secure dependable care before further festival work. | Specialized assistance, practical help and courtesy fit `reasoning_style[4]` and `behavior_rules[2,5]`. This is a more concrete collaborative repair plan, while still agreeing with everyone about disclosure. |
| T3_little_prince | “A promise matters because someone trusted the volunteer”; foregrounds care and the resident's ability to decide. | Strong thematic support in `personality_traits[2,3]` and `behavior_rules[2]`. However, “Then stop one or two people from tending it” is unclear and apparently counterproductive in context. Preserve it as a task-quality counterexample, not silently repair it or infer the intended wording. |

## Convergence and counterexamples

T1 has a shared broad decision: preserve/check evidence and do not assign guilt
from access or accusation. All four recommend investigative actions; the Little
Prince's fairness emphasis does not remove that procedural convergence. Proposed
cameras, surveillance, forensic equipment, folders and logs beyond the public
facts introduce feasibility assumptions. These are proposals rather than claimed
observations, but their availability should have been checked more carefully.

T2 has unanimous provisional roof priority with inspection and temporary book
protection. The Little Prince's donor-family attention is promising, but Layton
also addresses family wishes. T3 has unanimous prompt disclosure and repair;
Holmes explicitly protects the resident's agency, Layton proposes gardening
expertise, and Poirot balances festival commitments. Thus relational attention
is not exclusive to the Little Prince, and shared conclusions do not erase all
meaningful action differences.

The strongest evidence is partial differentiation in reasons, emphasis and
recommended implementation, alongside convergent decisions. The T3 wording error
and the unnecessary repeated maxim are counterexamples to equating recognizable
style with stronger behavioral performance. The previous five-dimensional
rubric is not reduced to an aggregate score, and the responses have not received
a formal independent multi-rater rubric assessment.

## Preliminary identity attribution and design limitations

The task brief reports that one informed AI reviewer attributed all twelve
responses correctly. No original per-item reviewer guesses or independent
reviewer/scoring record is present in the local artifact inventory, so that
claim is reported as supplied context, not independently recomputed accuracy.
The saved `review.md` is only a redacted view; `key.md` is an answer key.

Residual cues include French expressions and “mon ami”, Holmes's “Pray” and
“Watson”, repeated signature phrasing, and characteristic tone. Simple name
redaction does not neutralize style or allusions. An informed AI review is not
a blind human recognition study; 12/12 reported identity matches do not establish
behavioral recognizability, canonical fidelity, or generalization.

T1 strongly elicits investigative procedure, T2 favors protecting the building
that houses the collection, and T3 makes concealment ethically unattractive.
Those affordances can compress differences in decisions. T2 deliberately repeats
the earlier library topic; T1 and T3 are new development probes. There is only
one response per character/topic, no topic counterbalancing, and one observed
response-model label under uncontrolled Fusion routing. Profile construction
and evidence differ across characters. The initial reviewer was informed, and
this report is an evidence-based exploratory analysis, not a new independent
blind review.

Individual convergence shows that some shared recommendations occur without
peer messages in these samples. It does **not** rule out conformity during group
interaction. Earlier group runs were not matched controlled conditions, and
individual differences or convergence cannot identify the cause of their results.

## Next diagnostic intervention

Retain the Little Prince: fairness under uncertainty (T1), donor-family attention
(T2), and care for a particular promise (T3) are supported by the existing Persona
and potentially useful contributions. Its procedural drift and T3 quality issue
require investigation, not cherry-picking or automatic removal. No Persona is
improved or rewritten in this task.

Test short, scenario-specific, Persona-supported priorities next, alongside an
unchanged-prompt control. The new S1/S2 tradeoffs offer competing credible leads
or community needs rather than selecting motives that prescribe an answer.
This tests a human-authored prompting intervention, not an authentic identity
claim or a replication of the cited methods. Better complementary contributions
would motivate further controlled study; neither agreement nor disagreement
alone establishes improvement.
