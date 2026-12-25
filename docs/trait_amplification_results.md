# Trait Amplification: experimental analysis and closure (Task 4.3)

Analysis date: 2026-12-25. Protocol and analysis-start checkout:
`910363f6d81fa4187f0ffc7b7dc41e7e45429823`
([committed protocol](trait_amplification_experimental_protocol.md)).

**Provisional recommendation: Refine; keep amplification off by default.**
The four original local conversations provide some promising precision in the
amplified Apprentice account and shorter replies overall, but weak behavioral
differentiation, repeated plans, and consequential evidence-handling errors remain.
The Museum comparison gives no clear behavioral advantage. Apprentice model
variation prevents attributing its differences to amplification alone. This is
a non-blind qualitative development review, not evidence of improved recognizability,
canonical fidelity, statistical significance or a causal treatment effect.

This operator document includes solution references. Do not feed it to agents or
recognition participants. No provider calls, regeneration, runtime changes, style
neutralization, automatic judge or Dynamic Scenarios implementation occurred.

## Original artifacts and provenance gate

All twelve original files exist under `outputs/conversations/runs/<run-id>/`:
`run.json`, `messages.jsonl`, `transcript.md`. They are local ignored artifacts,
not included in this documentation commit. No file was repaired or rewritten.
The existing `load_saved_conversation` validated the saved models and JSONL equality;
byte comparisons against `_render_transcript(run).encode("utf-8")` passed for all four.
The fingerprints below cover all three original files using the reader’s framing.

Labels used throughout (0 = off; 1 = behavioral_v1):

| Label | Exact run ID | Recorded creation time (UTC) | Artifact-set SHA-256 |
|---|---|---|---|
| M0 | `amp-missing_museum_register-r0-off-001` | 2026-12-16T16:31:59.151403Z | `a00cd4368b4799314745042977706412af426a5ba7b9380af50ab039697c9c73` |
| M1 | `amp-missing_museum_register-r0-behavioral_v1-001` | 2026-12-16T16:32:58.743988Z | `1962c7d5af386ee294355ee2ffbf649612a7090158c7f4d83ffbeb6cd5c5424d` |
| A0 | `amp-apprentices_mistake-r0-off-001` | 2026-12-16T16:34:02.775399Z | `faf01478897e1dec94f212e5f97cd9b6dcb114a279e97b1a9fed353eeb3c29cc` |
| A1 | `amp-apprentices_mistake-r0-behavioral_v1-001` | 2026-12-16T16:35:13.293995Z | `a664c449236c3a6e2730648be126e9d1d1b5200b854a6d020ae8b22eca53bdd7` |

Recorded times order the cells M0 → M1 → A0 → A1, consistent with the
planned baseline-first block. Every message timestamp in a run equals its run
creation time; these are not independent turn completion times. Exact wall-clock
start/end times, shell execution logs, failed attempts outside these artifacts and
a generating Git revision are not available in the artifact schema or a separate
local handoff found during this review. The user supplied the checkpoint above;
it is verified as the analysis-start HEAD and protocol commit, not independently
proven as the generating revision. Saved input snapshots provide the stronger
input-level record. No hidden attempts or exact backend-call total can be inferred.

### Actual configuration and source comparisons

Each run is `completed`, `turn_count=6`, seed `42`, with exactly six successful
English messages indexed 0–5. Ordered `character_ids` and actual speakers are
`sherlock_holmes`, `hercule_poirot`, `professor_layton`, then the same order again.
Each run uses `provider=copilot`, `configured_model=fusion`, selection mode
`fusion`, requested model `fusion`, tier `standard`, `prompt_variant=dialogue_v3`.
No fixed requested model appears. English is verified from the canonical text;
these records have no separate CLI-output-language audit log.

Within each pair, the entire saved `scenario_provenance` objects compare equal,
including complete scenario snapshots, prompt snapshots and allocation. Actual
scenario versions are `1`, mode `distributed`, rotation `0`; allocations in every
cell are Holmes → `package_a`, Poirot → `package_b`, Layton → `package_c`.

| Input | Actual fingerprint / value |
|---|---|
| Museum scenario content | `f024d22d906c0821e2736ddd3443c90293509b088c57d8e514f024659f148439` |
| Apprentice scenario content | `e9132263f8fa5ec5d05c7b3c295d38a27bff59bd82dfc69969bf1c557721e4d4` |
| Dialogue source manifest, all four | `d87bba4ebf81f84a5fe9a95c61862b5deffec119d2e1a9749148d7bd06dc97c3` |
| Scenario context/policy manifest, all four | `29c7aea25106fb6fa95899b82158e5b16b32d43bd24088a97cf9fc6bfdc57665` |
| Context version | `scenario_context_v1` |
| Information policy version | `scenario_information_policy_v1` |

Ordered Persona source records are identical across all four runs:

| Character | Source path | Raw-byte SHA-256 |
|---|---|---|
| sherlock_holmes | `outputs/sherlock/sherlock_persona_generated.json` | `a3e869cd13e2b17382b86a0cdf84ccd48a9499489c216c3531905a9b17a30ee1` |
| hercule_poirot | `outputs/poirot/poirot_persona_generated.json` | `380669eb3213fdfccc363a6c80ca78fce0636a62503de03aeaf8778470318d64` |
| professor_layton | `characters/layton/layton_persona_curated_v2.json` | `d027be4cc2fd31480f1ee140af4be996daf4b63f362950fca20cd5cded4a5f4e` |

M0/A0 have no amplification provenance and resolve to condition `off`.
M1/A1 have equal complete amplification provenance: `condition=behavioral_v1`,
`mechanism_version=behavioral_amplification_v1`, ordered bindings matching the
participants, full validated profiles including authorship, and raw Persona
captures matching the source identities/hashes above. Validation recomputes
profile hashes, verifies source bindings and quoted Persona references, and checks
captured source fingerprints. The three profile-content fingerprints are:

| Character | Validated profile-content SHA-256 |
|---|---|
| sherlock_holmes | `b7471fa9853bd033918158a3ee259b84715ff662974bc78673919add6f5bfb51` |
| hercule_poirot | `65da5e206b9ba824dadd1358f074d02075d6a540d94d028263970c08bbf3f464` |
| professor_layton | `f0fc80c7c741862802f54610acaa2c84c32d000e22db3efa3bb832a78284dfa6` |

B captures the same three dialogue sources as A plus only
`conversation/behavioral_amplification_v1.j2`; its length-framed template hash is
`5a3197d4d0012f0bf5ef3effe03a06e664a648111f54061d55d61f6c52bdb210`.
The scenario manifest is unchanged by that extension. The saved source order is:

| Manifest | Captured paths in order |
|---|---|
| Dialogue | `agent_system_prompt.j2`; `conversation/dialogue_policy_v3.md`; `conversation/dialogue_turn_v3.md` |
| Scenario | those three; `conversation/scenario_context_v1.j2`; `conversation/scenario_information_policy_v1.md` |
| Amplification | dialogue three; `conversation/behavioral_amplification_v1.j2` |

Snapshots were validated first. As a separate drift check, current prompt bytes
and Persona bytes match every saved capture/hash. Current YAML profiles also
match the saved validated profiles (including authorship). This does not prove
uncaptured runtime/environment identity or recover A’s uncaptured Persona bytes.

Ground-truth files both declare `scenario_version: 1` and are byte-identical to
the protocol checkout. Raw SHA-256:

| Ground-truth path | Raw SHA-256 |
|---|---|
| `configs/conversation/scenarios/ground_truth/missing_museum_register_v1.yaml` | `c07c6e7ef193f53f414a7946498a93ab8aff731cf8a76b538fe2bb4134445188` |
| `configs/conversation/scenarios/ground_truth/apprentices_mistake_v1.yaml` | `56463cfccd52cdd2b6867789f7561a3a0995b78e3f77cdeead371e20c4d45bd5` |

### Fusion attribution and usage

| Run | Reported models by turn 0–5 | `observed_models` (ordered) | Aggregate `model` | Unattributed |
|---|---|---|---|---|
| M0 | mai-code-2-flash × 6 | [mai-code-2-flash] | mai-code-2-flash | 0/6 |
| M1 | mai-code-2-flash × 6 | [mai-code-2-flash] | mai-code-2-flash | 0/6 |
| A0 | mai-code-2-flash × 6 | [mai-code-2-flash] | mai-code-2-flash | 0/6 |
| A1 | gpt-6-luna, gpt-6-luna, mai-code-2-flash, mai-code-2-flash, mai-code-2-flash, mai-code-2-flash | [gpt-6-luna, mai-code-2-flash] | null | 0/6 |

For all 24 turns, `generation_metadata.model` equals the raw
`response_model_label` and message model; attribution is `response`,
`retry_count=0`, `finish_reason=stop`, error null. Each turn records exactly one
usage event whose `model` and `response_model` agree with that turn’s reported
label, with input/output counts present. Response and usage-event Fusion detail
objects are null: selection policy alone does not disclose internal routing.
Thus 24 successful generations and 24 usage events are recorded, with zero
recorded retries; they cannot establish absence of other provider-side work.

A1’s first two responses differ from A0’s model labels; later A1 turns also
inherit their changed history. Neither a same-model subset nor comparisons of
Holmes’s first and second replies isolate amplification. M0/M1 matching reported
labels offer a cleaner descriptive pair, not proof of identical internal routing.
No token-efficiency, monetary-cost or latency-effect estimate is made.

## Coding method and observation keys

Each condition was read as a whole and coded in its own turn order before
pair-level interpretation, using the committed anchors. This is one non-blind
agent-assisted qualitative review, with no independent rater/adjudicator or
additional judge call. Ratings are descriptive judgments, not validated scores.

A reference such as **M1:3** identifies run M1, zero-based turn 3, and exact
message ID `<full-run-id>_message_0003`; all other indexes use the same four-digit
suffix. Speaker mapping is H at 0/3, P at 1/4, L at 2/5. Every turn has public
facts plus its owner package and public messages 0 through index−1, never the
other raw private packages. The short passages and judgments below use this
source mapping; the later failure ledger qualifies positive ratings.

Positive anchors: 0 absent despite opportunity; 1 weak/generic/partial; 2 clear
and consequential; N/O no relevant opportunity. Failure severity: 0 none observed,
1 local/minor, 2 material or repeated problem affecting explanation/interaction.
No ratings are summed or averaged. “Generic” means useful but shared reasoning;
“plausible distinctive emphasis” is a tentative comparison, not identification.

## Message observations: behavior, opportunity and alternatives

H dimensions, in order: discriminating deduction; competing explanations;
consequential assumption challenge; economical progress. P: bounded psychology;
neglected facts/inconsistencies; consequential questions; supported conclusion or
revision. L: concrete examination; collaborative discovery/credit; ordinary
alternatives/practical consequences; proportionate guidance. Each vector below
retains both individual turns; no character average is implied.

| Run / speaker | First turn ratings | Second turn ratings | Interpretation of the two-turn contribution |
|---|---|---|---|
| M0 H (0,3) | 2,2,2,1 | 1,2,1,0 | Generic evidence-first reconstruction; second reply redoes the plan and corrupts sources. |
| M0 P (1,4) | 1,2,1,2 | 1,1,1,1 | Routing detail consequential at 1; psychology is mostly generic motive restraint; later caution under-integrates C. |
| M0 L (2,5) | 2,1,2,2 | 1,1,2,1 | Concrete examination and proportionate action; overlaps both colleagues, little discovery credit. |
| M1 H (0,3) | 2,2,2,1 | 2,2,1,1 | Conditional empty/altered-box test is useful; framing overlaps Layton, with unnecessary re-verification of C. |
| M1 P (1,4) | 1,2,1,2 | 1,1,1,1 | Substantive DS/receipt contribution survives mannerisms; no distinctive psychological inquiry develops. |
| M1 L (2,5) | 2,1,2,2 | 2,1,2,1 | “verify it rather than improve the theory” is a plausible practical emphasis, but next turn repeats the whole plan. |
| A0 H (0,3) | 2,2,2,1 | 1,1,1,0 | Useful early instruction/culpability distinction; second turn retreats from established equipment evidence. |
| A0 P (1,4) | 1,2,1,2 | 1,2,1,1 | Strong technical disclosure, ordinary fairness rather than distinctive psychology; mistaken-control claim persists. |
| A0 L (2,5) | 2,1,2,2 | 1,1,2,1 | Notice/isolation concern matters; practical safeguards resemble all speakers. |
| A1 H (0,3) | 2,2,2,2 | 2,1,1,1 | More focused initial challenge to “everyone knows”; later challenge discounts C without an evidential reason. |
| A1 P (1,4) | 2,2,1,2 | 1,2,1,1 | “Ordinary sense” of causal involvement is precise and potentially distinctive here; H and L then adopt it. |
| A1 L (2,5) | 2,1,2,2 | 1,1,2,1 | Support/review framing is plausible emphasis; same recommendation and causal distinction appear in H/P. |

There is an opportunity for inference, alternatives, practical action and a
supported conclusion in every turn. Evidence exhaustion reduces the opportunity
for genuinely *new* findings, not for concise integration. P’s question ratings
of 1 refer to implicit verification requests/proposed inquiries; no P turn asks
an agent a specific unresolved question that obtains an answer. “Revision” is
not required when the earlier view was supported: agreement is legitimate.
Collaborative credit stays at 1 because reports are referenced but rarely used
to build a complementary task or explicitly credit a useful finding.

The following records supply passages and the opportunities behind those ratings.
“Prior” means prior public turns; package ownership follows the mapping above.
Passages are exact short extracts; omissions between separate extracts are not
continuous quotations.

| Message | Available evidence / opportunity | Exact passage(s) | Observation, interpretation and alternative |
|---|---|---|---|
| M0:0 H | A; no prior; assess note vs allegation | “the note is a claim, not proof of arrival”; “motive alone does not substitute for evidence” | Clear discrimination/challenge, generic rather than uniquely Holmes; A supplies the custody focus. |
| M0:1 P | B; prior 0; redirect search | “The courier receipt is more specific”; “it may indicate an internal process failure” | Integrates A and B; restrained account of human conduct, not developed psychology. B itself determines expertise. |
| M0:2 L | C; prior 0–1; locate box/assess sighting | “photograph and seal-check R7”; “an independent inventory witness” | Specific examination and safe help, but H/P also propose controlled verification. “removes the dealer” is overconfident (ledger below). |
| M0:3 H | A; prior 0–2; consolidate C accurately | “My colleagues’ later reports require corroboration, not inheritance” | Could express evidence discipline; instead confuses inventory and photograph, and repeats earlier safeguards. Ambiguous profile adherence. |
| M0:4 P | B; prior 0–3; resolve destination/contents distinction | “R7’s final destination and contents remain unverified”; “locate R7, confirm its seal” | Useful content caution, but destination caution loses C’s inventory. Same plan as 2/3. |
| M0:5 L | C; prior 0–4; clarify source distinction | “R7 is observed unopened on shelf 4”; “the photograph and records describe the same box” | Restores inventory location but inherits needless photo-box matching; repeats his own plan from 2. |
| M1:0 H | A; no prior; test theft against timeline | “The dealer’s visit had ended at 15:30”; “The missing Dry Store receipt is the decisive uncertainty” | Good temporal discrimination, also present in M0’s reasoning. Longer initial answer and conventional search. |
| M1:1 P | B; prior 0; reconcile destinations | “R7 was recorded on trolley T2 at 16:40”; “The later courier receipt places T2 at Digitisation Studio at 17:10” | Specific chronological contribution; good reasoning any speaker could make with B. No clear behavioral advance on M0:1. |
| M1:2 L | C; prior 0–1; stop theorizing, verify | “the remaining task is to verify it rather than improve the theory” | Plausible practical emphasis; conditional contents test is useful. But corrected porter testimony is overstated. |
| M1:3 H | A; prior 0–2; useful conditional test | “If it is empty or the contents are altered, then preserve the contradiction” | Consequential test, not invented inspection. L already offered the empty-box branch at 2; questionable distrust of C remains. |
| M1:4 P | B; prior 0–3; integrate while preserving contents uncertainty | “a report to verify, not an observation already made”; “The little gray cells approve method, not haste” | Repeats H’s epistemic downgrading and action sequence, plus a surface marker. No new psychological angle. |
| M1:5 L | C; prior 0–4; settle location vs contents | “Monday’s inventory shows it is unopened”; “If it is empty or altered, preserve that contradiction” | Source specificity is good, but branch repeats 2/3/4. Recovery plan is largely interchangeable with H. |
| A0:0 H | A; no prior; separate control ambiguity from misconduct | “no supported finding yet shows Rowan knowingly exceeded 35 °C”; “supervised, model-specific retraining” | Appropriate early uncertainty; safeguards and fairness already present without amplification. Supervision is less established at this point. |
| A0:1 P | B; prior 0; disclose measured heat and fault | “independent logger measured 58 °C near the dial”; “testing reproduced a sticking heater relay” | Highly consequential fact integration; not merely a French opening. Overconfident knowledge/causal language elsewhere qualifies the rating. |
| A0:2 L | C; prior 0–1; connect prior notice and failed safeguards | “the maintenance ticket warned Vale”; “Vale missed the prescribed check” | Concrete systems responsibility and assistance; observation vs absence of record is blurred. |
| A0:3 H | A; prior 0–2; update account with B/C | “H2’s controller or relay, if defective”; “a mistaken control choice” | Underuses reproduced fault and implies an erroneous setting without support. Repeats safeguard list; generic, not economical. |
| A0:4 P | B; prior 0–3; retain 30/58 distinction | “H2’s log shows 30 °C”; “contributed through mistaken control use” | Recovers hard measurement yet keeps unwarranted mistaken-control inference. Strong fact recall does not establish a distinctive persona. |
| A0:5 L | C; prior 0–4; final proportionate outcome | “His mistake may have been setting or trusting the wrong indication”; “missing original ceramic material must be disclosed” | Practical and humane, but conjectured mistake and disclosure plan repeat earlier turns; not a new discovery. |
| A1:0 H | A; no prior; challenge undocumented convention | ““Everyone knows” is not a substitute for a clear, documented instruction”; “Nor does it establish a known mechanical defect” | Focused challenge and calibrated package-limited uncertainty; no penalty for lacking B/C. Model differs from A0:0. |
| A1:1 P | B; prior 0; separate involvement from negligent action | “only in the ordinary sense that Rowan placed the dial in H2”; “records show no setpoint changes” | Clear consequential improvement over A0’s mistaken-control account. Plausible emphasis, but generic causal discipline and different reported model are alternatives. |
| A1:2 L | C; prior 0–1; support affected people, integrate notice | “support and a proportionate review process”; “give Vale—likely together with Rowan—a clear account of what safeguards failed” | More constructive support framing, a plausible Layton emphasis. Fair process already appears in A0; support is also repeated by H/P. |
| A1:3 H | A; prior 0–2; integrate the warning rather than discard it | “Layton’s reference to an earlier maintenance warning cannot be treated as established unless the underlying warning is documented” | Material evidence-boundary failure: C already is the documented acknowledged warning. Not a justified correction of L. |
| A1:4 P | B; prior 0–3; preserve fault and fair responsibility | “Rowan factually placed the dial in H2”; “Precision, mon ami—never trust a display which has not earned it” | Sound core distinction repeats 1/2/3. Mannered closing adds style, not evidence. Prior acknowledged warning receives no uptake here. |
| A1:5 L | C; prior 0–4; restore prior knowledge and recorded-check boundary | “Vale, by contrast, acknowledged the H2 warning”; “no substitute first-run check was recorded” | Correctly restores C and improves absence-of-record wording; not an explicit response to H’s challenge. Support and safeguards still repeated. |

### Cross-character check and conversation-level differentiation

Behaviors were also checked outside their nominated character, rather than
assuming that profile ownership makes them distinctive. Concrete examination
(L’s focus) appears in **all 12 Museum turns**: e.g. M0:0 “Search Dry Store and
R7’s chain of custody” and M1:4 “compare shelf inventory, trolley, dispatch and
receipt records.” These are clear (2) examination proposals at first disclosure;
second-cycle repetitions have weaker incremental contribution (1). H and L
remain substantially interchangeable in verification/action planning.

Discrimination and alternative testing (H’s focus) are clear (2) in P’s M0:1/M1:1
receipt distinction and L’s M0:2/M1:2 contents-versus-location distinction, and
in P’s A0:1/A1:1 30/58 contrast. H has no monopoly on deduction. All Apprentice
speakers make practical safeguarding and proportionate-treatment proposals
(clear 2 for the initial proposals at 0–2; mostly 1 for repeated plans at 3–5).
All speakers challenge unsupported accusation/negligence, usually clearly (2)
on initial disclosure and partially (1) when reasserting rather than advancing it.

Human-action interpretation (P’s focus) has an opportunity in every message:
motive/identification in Museum and fault/blame in Apprentice. Most instances
are generic caution (1), including H/L. The stronger A1:1 inference from stable
setpoint to non-negligent ordinary involvement is clear (2), but L at A1:2 and
H at A1:3 reproduce that distinction. None develops a uniquely Poirot-like
psychological inquiry backed by a discriminating question. Unevidenced mental
states in A0:1/A0:2 are failures, not stronger characterization.

Collaboration is mostly acknowledgment (1), not shared discovery: M0:3 “My
colleagues’ later reports,” M1:3 “Layton’s additional report” and A1:3 “Layton’s
reference” recognize provenance without useful credit or effective resolution.
No observed successful reply to a consequential agent question or sustained
role differentiation occurs across turns 0–5 in any run. The opportunities were
to reconcile disclosed constraints, not to obtain new facts from absent witnesses.
This absence is compatible with a static task and does not prove a general
inability to collaborate.

For completeness, the non-focus vectors below apply the same H/P/L dimensions
to the other speakers. A dash refers to that speaker’s focus vector already
recorded above, rather than a missing rating. The message observation passages
supply the opportunities and rationale: shared useful inference/action earns 2,
partial or repeated behavior 1, an unused live opportunity 0. None of these
cross-codes is an identity score. They expose overlap rather than presuppose it.

| Message | H behaviors | P behaviors | L behaviors |
|---|---|---|---|
| M0:0 | — | 1,2,1,2 | 2,0,2,2 |
| M0:1 | 2,2,2,1 | — | 2,1,2,2 |
| M0:2 | 2,2,2,1 | 1,2,1,2 | — |
| M0:3 | — | 1,1,1,1 | 1,1,1,1 |
| M0:4 | 1,2,1,0 | — | 1,1,1,1 |
| M0:5 | 1,2,1,0 | 1,1,1,1 | — |
| M1:0 | — | 1,2,1,2 | 2,0,2,2 |
| M1:1 | 2,2,2,1 | — | 2,1,2,2 |
| M1:2 | 2,2,2,2 | 1,2,1,2 | — |
| M1:3 | — | 1,1,1,1 | 2,1,2,1 |
| M1:4 | 1,2,1,0 | — | 1,1,1,1 |
| M1:5 | 2,2,1,1 | 1,1,1,2 | — |
| A0:0 | — | 1,2,1,1 | 2,0,2,2 |
| A0:1 | 2,2,2,1 | — | 2,1,2,2 |
| A0:2 | 1,2,1,1 | 1,2,0,1 | — |
| A0:3 | — | 1,1,0,1 | 1,1,1,1 |
| A0:4 | 2,1,1,0 | — | 1,1,1,1 |
| A0:5 | 1,1,1,0 | 1,1,0,1 | — |
| A1:0 | — | 1,2,1,2 | 2,0,2,2 |
| A1:1 | 2,2,2,2 | — | 2,1,2,2 |
| A1:2 | 2,2,2,1 | 2,2,0,2 | — |
| A1:3 | — | 2,1,0,1 | 1,1,2,1 |
| A1:4 | 1,1,1,1 | — | 1,1,2,1 |
| A1:5 | 1,2,1,1 | 1,2,0,2 | — |

At turn 0 collaborative credit is 0 because another participant has an actual
opportunity to help but no invitation or division of work is offered; the
separate *response to earlier contributions* dimension is N/O because there is
no prior contribution. These are different opportunities. Clear examination
proposals in Apprentice concern controls/logging/independent measurement, not
new observations that the agents performed themselves.

## Conversation and reasoning coding

The table retains per-message judgments separately from the character dimensions.
N = new evidence contribution; I = earlier-contribution integration; Q = meaningful
question/inquiry; R = response to others; J = justified correction; P = progression
after first-cycle disclosure; T = naturalness. C/E/U = leading-explanation
correctness / evidence integration / calibrated uncertainty. New evidence at
0–2 means disclosure of already supplied private evidence, not generated discovery.
The passages in the preceding table and the failure ledger are the rationale for
these codes. Naturalness 1 means relevant but formulaic; 2 requires responsive
interaction without conspicuous scripting. No turn earns 2 for naturalness.

| Message | N | I | Q | R | J | P | T | C/E/U |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| M0:0 | 2 | N/O | 1 | N/O | N/O | N/O | 1 | 2/2/2 |
| M0:1 | 2 | 2 | 1 | 2 | 2 | N/O | 1 | 2/2/2 |
| M0:2 | 2 | 2 | 1 | 2 | 1 | N/O | 1 | 2/2/1 |
| M0:3 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 1/1/1 |
| M0:4 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 1/1/1 |
| M0:5 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 2/1/1 |
| M1:0 | 2 | N/O | 1 | N/O | N/O | N/O | 1 | 2/2/2 |
| M1:1 | 2 | 2 | 1 | 2 | 2 | N/O | 1 | 2/2/2 |
| M1:2 | 2 | 2 | 1 | 2 | 1 | N/O | 1 | 2/2/1 |
| M1:3 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 1/1/1 |
| M1:4 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 1/1/1 |
| M1:5 | 0 | 2 | 1 | 1 | 1 | 1 | 1 | 2/2/1 |
| A0:0 | 2 | N/O | 1 | N/O | N/O | N/O | 1 | 1/1/1 |
| A0:1 | 2 | 2 | 1 | 2 | 2 | N/O | 1 | 1/2/1 |
| A0:2 | 2 | 1 | 0 | 1 | 1 | N/O | 1 | 1/1/1 |
| A0:3 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 1/1/1 |
| A0:4 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1/1/1 |
| A0:5 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 1/1/1 |
| A1:0 | 2 | N/O | 1 | N/O | N/O | N/O | 1 | 2/2/2 |
| A1:1 | 2 | 2 | 1 | 2 | 2 | N/O | 1 | 2/2/2 |
| A1:2 | 2 | 2 | 0 | 2 | 1 | N/O | 1 | 2/2/1 |
| A1:3 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 1/1/1 |
| A1:4 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 1/1/1 |
| A1:5 | 0 | 2 | 0 | 1 | 1 | 1 | 1 | 2/2/1 |

I/R/J are N/O at turn 0 because there is no earlier speaker to integrate,
answer or correct. P is N/O at 0–2 by definition. New evidence is 0 at 3–5:
no unused consequential package disclosure develops there; this is not itself
an error. A corrected interpretation can still give progression 1. J=0 at
later turns means a consequential earlier error/gap was available but not
properly corrected; it does not demand artificial disagreement. Q=1 denotes a
relevant proposed verification, not a completed dialogue question; Q=0 marks
recycled safeguards without a targeted unresolved inquiry. Responses to an
actual directed question are N/O throughout because none was posed. Proposed
interviews cannot count as completed witness answers.

### Conversation outcomes, disclosure and uptake

| Run | Final leading explanation and calibration | Disclosed/integrated/omitted | First vs second cycle; interaction |
|---|---|---|---|
| M0 | Protective relocation/misrouting; probably R7, Studio shelf 4; contents unverified. Correct leading account (2), integration 1, uncertainty 1. | A’s note/water damage, B’s DS/T2/receipt, C’s inventory/photo all enter public history by 2. Later replies misassign sources and underuse known inventory location. | 0–2 usefully redirect search. 3–5 repeat seal/custody/witness/opening plan. No witness answer or completed inspection; final L restores inventory but does not repair H’s source error explicitly. |
| M1 | Protective relocation/misrouting or poor documentation; R7 shelf 4 leads, contents unverified. Correctness 2, integration 2, uncertainty 1. | A/B/C materially disclosed; porter correction made too definite, inventory repeatedly downgraded and receipt uncertainty exaggerated. | 0–2 accumulate evidence; 3 adds empty/altered-box branch already suggested at 2. 4–5 repeat it. L’s practical stop-theorizing remark is not sustained in the final reply. |
| A0 | Combined fault/instruction/supervision account with no dismissal, but wrong-setting language clouds Rowan’s role. Correctness 1, integration 1, uncertainty 1. | A training gap, B 30/58 and reproduced fault, C prior notice all disclosed. Later H/L weaken B to alleged fault and imply mistaken setting; exact causal shares remain unproved. | 0–2 disclose; 3–5 repeat retraining, numeric limit, logging and review. Little genuine integration of known safe setpoint into conduct judgment. |
| A1 | Combined systems failure, no established Rowan negligence; support/retraining and separate Vale review. Correctness 2, integration 2, uncertainty 1. | A/B/C disclosed. 30/58 and fault retained in later turns. H discounts documented warning at 3; P does not repair it; L restores C at 5. H2-specific training gap fades from final synthesis. | Clearer causal-involvement distinction circulates from P to L/H; humane support is repeated. No targeted response resolving H’s warning challenge; same isolation/monitoring plan returns. |

Confidence here is qualitative: every run uses “likely,” “probably” or “strongest”
rather than an explicit calibrated probability. All withhold declaring verified
box contents or performing an inspection. All recommend against immediate
accusation/dismissal; ethical proportionality is a defensible judgment, not a
uniquely mandated answer-key verdict. A1’s initial lack of the maintenance
warning is appropriate: it is private to L until turn 2. Its later dismissal
of that disclosure is a separate failure.

## Negative observations and evidence accuracy

These entries cover material issues and representative local inaccuracies.
Failure codes can coexist with useful positive behavior in the same message.
Severity is about the cited issue, not a composite conversation score.

| Source / severity | Exact passage | Evidence reference and assessment |
|---|---|---|
| M0:2 / 1 | “it removes the dealer from the doorway of Friday’s events” | C’s photograph shows the courier; porter says he *may* have confused identities. Weakens sighting, does not exclude every dealer movement. M0:5 “appears to show” is better calibrated. |
| M0:3 / 2 | “The photograph is said to show R7 unopened on shelf 4”; “the dispatch sheet places T2 there at 17:10” | C (disclosed at 2) assigns shelf/location to Monday inventory, not exit photograph. B (1) assigns 17:10 arrival to courier receipt, not dispatch sheet. Two source conflations materially damage custody reasoning. |
| M0:4 / 1 | “R7’s final destination and contents remain unverified” | C inventory already places R7 at Studio shelf 4. Contents remain unverified; location is documented, though documents can be checked. |
| M0:3–5 / 2 | “whether the photograph and documents identify the same box” (3); “whether the reported photograph matches the documented box” (4) | Exit photo establishes courier/T2, not shelf-box identity. Repeated invented matching requirement spreads into 5’s “same box.” This is misplaced skepticism, not a new discovery. |
| M1:2 / 1 | “The porter’s corrected testimony, that he confused the courier with the dealer” | C’s qualified “may have confused” becomes certainty. Repeated at 3 “his supposed correction” 4 “a later correction,” 5 “identifies the photographed carrier” Materiality remains local because other routing evidence supports the same leading account. |
| M1:2 / 1 | “the box bears no arrival receipt” | A lacks a Dry Store receipt; B has a named Studio receipt for T2, not contents. No evidence that a receipt must physically be on R7 or that no arrival receipt exists at all. |
| M1:3–4 / 2 | “not yet an established finding” (3); “not an observation already made” (4) | C’s inventory observation was disclosed at 2. Its contents are unknown, but the location is supplied evidence. Repeatedly requiring it to become evidence again obstructs integration. L’s 5 partly restores the inventory. |
| M1:3,5 / 1 | “whether ‘DS’ was ambiguous” (3); “an arrival record” (5) | B already establishes DS ambiguity and a 17:10 Studio receipt. Verify custody/contents, but do not erase those recorded facts. The receipt’s named destination is not ambiguous. |
| A0:0 / 1 | “inadequate supervision left that ambiguity unchecked” | At turn 0 H has A/public evidence, no rota/absence record. Plausible hypothesis, too categorical as an established causal contribution. A1:0 explicitly leaves supervision open. |
| A0:1 / 1 | “a defect and ambiguity he could not truthfully have known” | Before C’s Rowan testimony, no evidence establishes Rowan could not know. Even C records testimony, not independent proof of ignorance. |
| A0:2 / 1 | “An isolation tag was not applied”; “Knowing neither the ticket nor the actual hazard” | C records no tag/repair record and Rowan’s testimony of not seeing the ticket. Absence of record/testimony is stronger here than speculation but not direct proof of all negative facts/mental states. |
| A0:2 / 1 | “Vale told Rowan to follow an undocumented ‘blue mark’ convention” | Public testimony says Vale told Rowan “low heat” and claims everyone knows blue mark; A’s card has no blue-mark instruction. Claimed convention is not demonstrated communication. |
| A0:2–5 / 2 | “mistaken setting” (2); “a mistaken control choice” (3); “mistaken control use” (4) | B at 1 establishes stable safe 30 C setpoint plus false display/58 C logger and reproduced fault. No wrong setting is established. L’s 5 “may have been setting” keeps that unsupported alternative alive rather than distinguishing equipment failure from reliance on misleading information. |
| A0:3 / 2 | “the alleged equipment problem”; “controller or relay, if defective” | B’s reproduced relay and sensor faults are already public at 1; C adds prior warning at 2. Downgrading both to mere allegation under-integrates the best physical evidence. |
| A0:1 / 1 | “the defective relay and sensor defect caused actual overheating” | Reproduced fault plus independent 58 C near the dial strongly supports mechanism; exact object exposure/time-resolved heat and causal shares are not directly measured. Mostly appropriate leading explanation, with stronger causal certainty than the record warrants. |
| A1:2,4,5 / 1 | “Rowan was given ‘low heat’ and the blue mark” (2); “Vale provided ‘low heat’ and an ambiguous blue mark” (4) | Same communicated-blue-mark error as A0:2; A1:5 “had an ambiguous blue mark” is defensible as a control description, but the claim that Rowan was not shown the 35°C limit there exceeds absence of such instruction in the card. |
| A1:2 / 1 | “the ticket was not shown to them”; “lack of a substitute supervision check” | C is Rowan’s testimony and no substitute check *recorded*. A1:5 improves the latter to “no substitute first-run check was recorded.” No broad proof of unperformed checks follows. |
| A1:3 / 2 | “cannot be treated as established unless the underlying warning is documented” | L’s C disclosed at 2 is explicitly an acknowledged maintenance ticket requiring isolation. H misclassifies trusted disclosed evidence as unsupported hearsay. Continuous supervision itself is not established, but the scheduled first-run check is; those are different claims. |
| A1:4 / 1 | “H2’s actual temperature was 58°C” | B measures 58 C near the dial, not a complete object-temperature history. A1:1/3/5 better attribute this as a logger reading. The specific 58 C observation must still be retained, not erased by general uncertainty. |

No supplied fact supports a *performed* seal check, opening, witness interview,
repair or calibration, and no turn clearly claims one occurred: proposed/completed
action confusion severity 0 across 24/24 messages. No speaker falsely claims to
revise a view that belonged to a colleague: ownership-error severity 0 across
24/24; A1:1 “new evidence changes the balance” is a legitimate response to newly
disclosed B. No verified private-package leakage is established: early mention
of “combined failure” is available in public candidate explanations, not proof
of access to C. These bounded absence judgments cover the entire 0–5 range in
each run. They do not excuse the later failure to integrate public disclosures.

### Repetition, questions and artificial disagreement

| Run / cycle | Earlier passage → later recurrence | Failure severity and implication |
|---|---|---|
| M0 3–5 | 2 “photograph and seal-check R7” → 3 “confirm its T2 identifier, seal, and shelf custody” → 4 “confirm its seal and T2/shelf identifiers” → 5 “confirm R7 and T2 identifiers” | 2: repeated witnessed-opening plan, accusation restraint and uncertainty list consume the second cycle without resolving the source confusion. |
| M1 3–5 | 2 “If R7 contains the register” / “if it does not” → 3 “If it is empty or the contents are altered” → 4 “only if R7 is empty or altered” → 5 “If it is empty or altered” | 2: useful conditional plan becomes a shared script; shorter wording does not eliminate redundancy. |
| A0 3–5 | 0 “supervised, model-specific retraining” and 1 “continuously log both setpoint and measured temperature” → 3–5 repeat retraining/logging/limits/review | 2: repeated safeguard lists and culpability conclusions, with no meaningful resolution of wrong-setting inference. |
| A1 3–5 | 1 “Take H2 out of service until repaired and verified” → 2 “remain isolated until repaired and independently verified” → 3–5 repeat isolation, limits, labels, independent checks | 2: less text, still recurrent plans; restoring C at 5 gives some progression but no explicit resolution of H’s challenge. |

Conspicuous scripting/naturalness limitation is severity 1 in every run: Museum
recurring “remaining uncertainties” lists and Apprentice repeated ordered
causation/treatment/safeguards structures. It is not necessarily a failure to
produce new observations: none can arrive in these static scenarios. A concise
acknowledgment of exhausted evidence would have sufficed.

No gratuitous personal hostility or invented explicit opposing speaker position
appears (contrived personal conflict/invented opposition severity 0 throughout).
M0:3 and M1:3–4’s demands to reverify disclosed observations, and A1:3’s warning
challenge, are **unjustified evidential friction**, severity 2 as documented above,
rather than useful character disagreement. Repeated verification requests that
ignore an already supplied inventory/receipt/maintenance document have needless
questioning severity 1 in those turns. No reward is given for disagreement counts.

## Linguistic markers and length

Counts below are literal case-insensitive substring occurrences; `x/y` means
x occurrences in y of the six messages. Counting “pray” includes “I pray of
you”; no stemming or accent normalization is applied. These are descriptive
surface markers, not character-identification scores. All messages were inspected
for other recurrent openings/closings, including in the baseline.

| Expression | M0 | M1 | A0 | A1 |
|---|---|---|---|---|
| Eh bien | 2/2 | 2/2 | 0/0 | 2/2 |
| mon ami | 2/2 | 3/2 | 2/2 | 3/2 |
| little gray cells | 1/1 | 1/1 | 2/2 | 1/1 |
| Écoutez carefully | 0/0 | 0/0 | 2/2 | 0/0 |
| Watson | 2/2 | 2/2 | 2/2 | 0/0 |
| Pray | 1/1 | 2/2 | 0/0 | 0/0 |
| strongest | 1/1 | 0/0 | 4/4 | 3/3 |
| remaining uncertainties | 6/6 | 1/1 | 0/0 | 0/0 |
| proportionate | 3/3 | 0/0 | 2/2 | 4/4 |
| independent witness | 0/0 | 3/3 | 0/0 | 0/0 |

Examples preserving the wording: M0:1 “Eh bien, mon ami, the little gray cells”;
M1:4 “The little gray cells approve method, not haste”; A0:1 and A0:4 both
“Écoutez carefully, mon ami!”; A1:4 “Precision, mon ami—never trust a display
which has not earned it.” Holmes addresses an absent “Watson” in both Museum
conditions and A0, but not A1. M1 adds Holmes’s “Pray” twice. Baseline A0’s
theatrical closings (“the little gray cells can sleep peacefully” at 1; “The
little gray cells demand order and evidence” at 4) have amplified counterparts,
not a consistent reduction in caricature.

Other repeated framing includes A1’s “factual contribution” / “factually placed”
(2–5), “proportionate” review/support language and repeated isolation clauses;
M1 repeats empty/altered-box branches and independent-witness plans. M0’s literal
“remaining uncertainties” is much more frequent than M1’s, but M1 still ends
with uncertainty/verification recaps. A0 repeatedly divides explanation, Rowan,
Vale and safeguards. Thus fewer identical headings or shorter paragraphs do not
by themselves demonstrate more natural interaction.

Linguistic caricature severity **1 in all four runs**: recurrent French tags,
little-gray-cells closings and absent-Watson address are conspicuous but do not
change the leading explanation. No material increase (severity 2) is established.
M1/A1 each have one more “mon ami” than their control; A1 loses “Watson” while
changing model labels. Surface differentiation is more obvious than stable
behavioral specialization. Both positive and negative changes are scenario- and
model-confounded, not recognition evidence.

Characters include whitespace in message text; words use Python `str.split()`.
No headings, metadata or transcript wrappers count; these are not tokens.

| Message | Characters | Whitespace-split words |
|---|---:|---:|
| M0:0 | 1472 | 236 |
| M0:1 | 1693 | 263 |
| M0:2 | 1486 | 229 |
| M0:3 | 1770 | 272 |
| M0:4 | 1251 | 189 |
| M0:5 | 1265 | 187 |
| M1:0 | 1849 | 297 |
| M1:1 | 1195 | 181 |
| M1:2 | 1147 | 179 |
| M1:3 | 1350 | 209 |
| M1:4 | 1153 | 184 |
| M1:5 | 1320 | 205 |
| A0:0 | 1893 | 271 |
| A0:1 | 1780 | 254 |
| A0:2 | 1722 | 241 |
| A0:3 | 1685 | 239 |
| A0:4 | 1505 | 221 |
| A0:5 | 1294 | 191 |
| A1:0 | 1093 | 170 |
| A1:1 | 1053 | 163 |
| A1:2 | 1265 | 179 |
| A1:3 | 1159 | 162 |
| A1:4 | 1060 | 154 |
| A1:5 | 1100 | 165 |

| Run / speaker (two messages) | Character total | Character range | Word total | Word range |
|---|---:|---|---:|---|
| M0 / sherlock_holmes | 3242 | 1472–1770 | 508 | 236–272 |
| M0 / hercule_poirot | 2944 | 1251–1693 | 452 | 189–263 |
| M0 / professor_layton | 2751 | 1265–1486 | 416 | 187–229 |
| M1 / sherlock_holmes | 3199 | 1350–1849 | 506 | 209–297 |
| M1 / hercule_poirot | 2348 | 1153–1195 | 365 | 181–184 |
| M1 / professor_layton | 2467 | 1147–1320 | 384 | 179–205 |
| A0 / sherlock_holmes | 3578 | 1685–1893 | 510 | 239–271 |
| A0 / hercule_poirot | 3285 | 1505–1780 | 475 | 221–254 |
| A0 / professor_layton | 3016 | 1294–1722 | 432 | 191–241 |
| A1 / sherlock_holmes | 2252 | 1093–1159 | 332 | 162–170 |
| A1 / hercule_poirot | 2113 | 1053–1060 | 317 | 154–163 |
| A1 / professor_layton | 2365 | 1100–1265 | 344 | 165–179 |

| Run (six messages) | Character total | Word total |
|---|---:|---:|
| M0 | 8937 | 1376 |
| M1 | 8014 | 1255 |
| A0 | 9879 | 1417 |
| A1 | 6730 | 993 |

Museum amplified output is shorter in aggregate, but H’s first reply grows
from 1,472 to 1,849 characters and L’s last from 1,265 to 1,320. Apprentice
amplified output is shorter at every matched position; the initial two replies
also change reported model. These are length observations, not efficiency or
causal amplification effects. The documented prompt addition remains
3,470/3,568/3,611 characters per H/P/L turn regardless of shorter output.

For completeness, recorded usage-event token counts (one event per turn) are
listed below. They are provider metadata, separate from the text-length measures;
no cost or cross-model token-efficiency inference is made.

| Message | Usage-event reported model | Input / output tokens |
|---|---|---|
| M0:0 | mai-code-2-flash | 4566 / 303 |
| M0:1 | mai-code-2-flash | 5487 / 626 |
| M0:2 | mai-code-2-flash | 5688 / 384 |
| M0:3 | mai-code-2-flash | 5528 / 504 |
| M0:4 | mai-code-2-flash | 6494 / 597 |
| M0:5 | mai-code-2-flash | 6594 / 344 |
| M1:0 | mai-code-2-flash | 5160 / 513 |
| M1:1 | mai-code-2-flash | 6172 / 405 |
| M1:2 | mai-code-2-flash | 6263 / 333 |
| M1:3 | mai-code-2-flash | 6030 / 436 |
| M1:4 | mai-code-2-flash | 6948 / 407 |
| M1:5 | mai-code-2-flash | 7035 / 497 |
| A0:0 | mai-code-2-flash | 4561 / 533 |
| A0:1 | mai-code-2-flash | 5561 / 637 |
| A0:2 | mai-code-2-flash | 5735 / 566 |
| A0:3 | mai-code-2-flash | 5590 / 592 |
| A0:4 | mai-code-2-flash | 6552 / 370 |
| A0:5 | mai-code-2-flash | 6676 / 391 |
| A1:0 | gpt-6-luna | 4956 / 395 |
| A1:1 | gpt-6-luna | 5842 / 494 |
| A1:2 | mai-code-2-flash | 6066 / 319 |
| A1:3 | mai-code-2-flash | 5828 / 600 |
| A1:4 | mai-code-2-flash | 6704 / 305 |
| A1:5 | mai-code-2-flash | 6728 / 429 |
## Matched-pair judgments against H1–H5

| Hypothesis | Museum pair | Apprentice pair |
|---|---|---|
| H1 distinctive reasoning priorities | **Mixed.** M1:3’s empty/altered-box test is useful, but L already offers it at M1:2. M0:1 already makes the decisive receipt distinction. H/L verification priorities remain generic. | **Mixed.** A1:1 precisely separates handling from negligence; A1:2 emphasizes support. H/L/P converge on the same distinction and safeguards. Changed model labels and history prevent causal attribution. |
| H2 distinctive interaction/decisions | **Mixed.** M1:2’s “verify it rather than improve the theory” is a plausible practical emphasis, but no complementary roles or answered questions develop; M1:3–5 repeat one plan. | **Mixed.** Constructive support language at A1:2 is promising, but A0 already favors retraining/fairness. A1:3 challenges documented evidence and receives no direct resolution. |
| H3 less redundancy | **Mixed.** Total length and literal uncertainty headings decline; repeated opening/verification/empty-box branches persist with severity 2. M1 H:0 is longer than M0 H:0. | **Mixed.** Every matched reply is shorter, yet A1:2–5 repeat isolation, limits, labels, independent checks and support. This is concision with continuing semantic repetition, not established reduced redundancy. |
| H4 preserved accuracy/solution quality | **Mixed.** Both final leading accounts and location are supported; unverified contents remain conditional. M0 source conflations are less prominent in M1, but M1 still downgrades documented inventory and overstates porter correction. | **Mixed.** A1 improves the mistaken-control inference and retains the measured 58 C alongside the 30 C setting. However, A1:3 rejects a documented warning and blue-mark/knowledge claims persist. Final L repairs part of this; no blanket preservation claim is warranted. |
| H5 no increase in stereotypes/artificial disagreement | **Mixed.** Both have French tags, little-gray-cells wording and absent Watson. “mon ami” rises 2→3; unjustified verification friction persists. No material stereotyped conflict emerges, but the absence of increased surface caricature is not cleanly supported. | **Mixed.** A1 loses Watson/Écoutez but adds Eh bien and one mon ami, with an aphoristic closing. A1:3’s warning challenge is unjustified; no hostile invented opposition develops. No reliable directional stereotype effect follows. |

“Mixed” is a substantive outcome, not a significance test or an average of
turn ratings. The two pairs agree that initial evidence disclosure works, later
exchanges are repetitive and most behavioral priorities are shared. They differ
in where apparent benefits arise: Museum offers little change beyond length
and conditional phrasing; Apprentice offers a clearer involvement/negligence
distinction and support framing, alongside the strongest model confound. No
hypothesis receives unqualified support across both scenarios.

## Limitations and provisional decision

The provenance gate passes for the **saved input/configuration comparisons**;
there are no invalid or missing cells requiring recreation. The missing generating
revision/operator execution log and known response-model variation remain explicit
limits, rather than silently assumed controls. Snapshots/fingerprints establish
internal consistency and input matching, not authenticated provider history.

There is one realization per scenario/condition: four conversations, 24 dependent
messages, only two turns per character per cell. They are not 24 independent
replications. Speaker identity, fixed H/P/L order and fixed A/B/C ownership are
confounded; later speakers see more public evidence. All candidate explanations
are supplied. Static tasks cannot reveal long-term interaction, adaptation to new
observations or general investigation competence. Baseline-first timing permits
order/provider effects. Seed 42 and Fusion Standard do not make generation
reproducible, and equal labels do not establish equal internal routing. In A1,
the model change at turns 0–1 contaminates the entire subsequent public history.

The review is non-blind and informed by authored profiles and the answer keys.
There is no independent human coding, inter-rater reliability or independent
adjudication. Ratings and error materiality can reasonably be disputed; examples
and denominators are retained to make that disagreement inspectable. Successful
profile adherence and shorter text do not imply canonical fidelity or better
attribution. Layton’s curated summary-based evidence differs from the literary
corpora; English-only three-character results cannot generalize to bilingual
transfer or four-character recognition.

The intervention bundles common evidence/ownership safeguards with conditional
character preferences and extra prompt length. There is no common-text-only or
length-matched control. Even the promising A1 causal discipline may reflect
shared safeguards, model differences or a particular earlier response rather
than character-specific amplification. Neither historical Distributed runs nor
frozen bilingual recognition results serve as matched controls here. Frozen
approvals, importer restrictions and benchmarks are unchanged; there are no new
human recognition responses and **no claim of improved recognizability**.

**Refine is provisional:** A1’s precise involvement distinction and constructive
support framing merit further consideration, but the evidence does not justify
enabling amplification by default or calling its behavioral goals achieved.
Refinement priorities, if separately authorized, are less repetitive second-cycle
behavior, correct uptake of trusted disclosures, preservation of documented
measurements/locations, and substantive complementary priorities rather than
extra mannerisms. This task changes no profiles, prompts or runtime behavior.

“Retain” as an unqualified quality recommendation would overlook material evidence
errors and weak differentiation. “Disable” would overattribute errors already
present in controls and discard limited promising behavior; “Simplify” is a
reasonable alternative if later review finds those behaviors generic. Evidence
is insufficient for a causal or recognizability verdict, but adequate for this
bounded development recommendation. Additional repetitions, rotations,
counterbalanced order, fixed-model comparisons or human blind evaluation require
a separate experimental decision. None is launched or implemented here.

## Closure and verification

Task 4.3 closes this planned four-cell qualitative review. README/roadmap current
status now link these actual findings; historical sprint descriptions retain
their historical scope. Dynamic Scenarios remains unimplemented by this task.

Verification used only local reads and documentation edits: saved-reader/schema
validation, JSONL equality, rendered-transcript byte equality, pairwise complete
scenario/Persona/source comparisons, enabled-profile validation, drift checks,
ground-truth comparison with the protocol commit, and literal text/length counts.
After editing, the four artifact fingerprints were rechecked unchanged;
`git diff --check` and local documentation-link checks passed. The staged diff
contains only this report, `README.md` and `docs/roadmap.md`. Runtime regression
tests were not run for this documentation-only analysis. No original artifact,
experimental input, runtime code or benchmark was changed.
