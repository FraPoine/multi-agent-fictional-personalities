# The Little Prince — methodology and quality review

## Scope and checkpoint
- Source repository: `FraPoine/multi-agent-fictional-personalities`, `main` at `826cb5a19e3c0cbc406d50e63520a24d908a2fd0` (inspected 2026-12-25).
- Only Antoine de Saint-Exupéry's **original novella** (*Le Petit Prince*, published in 1943). No television, cinema, adaptations, fandom, or invented canonical dialogue.
- Relevant scenes across **23 chapters** were inspected in the **French** original-language digital transcription on Project Gutenberg Australia, with character dialogue checked against the immediate narration where available; no original 1943 printed facsimile, manuscript transcription comparison, or official English translation was examined for stylistic equivalence.
- Context is part of the evidence. The Prince's own speech is distinguished from narrator description, reported thoughts, fox teachings, king teachings and other characters' words. The famous statements of the **fox** are not silently attributed to the Prince; narrator generalizations about adults and numerical obsession are not treated as spoken Prince dialogue.

## Why a summary corpus
- The copyright position differs by territory. The Syndicat national de l’édition documents France's special term and a **1 January 2033** public-domain date for this original work; CCdigitallaw discusses differing international treatment and separately protected translations. This package is not legal clearance for the character's commercial exploitation. The original French ebook is linked rather than copied; protected English editions/translations are neither sampled nor redistributed.
- Every `text` field is an **original English analytical summary** of a chapter-level event, not a quotation and not a claim about exact English diction. `source` references chapters of the French work; `metadata/entry_provenance.json` supplies URL, scene anchor, attribution basis and qualification.
- In repo, the seven-field JSONL contract has no explicit `evidence_kind`, hence a separate provenance sidecar is mandatory. The `confidence` values are editorial confidence in *scene/character attribution conditional on the online transcription*, not probability calibration, authenticity of translation, or persona fidelity.
- The supplied Persona is **manually curated** after reviewing evidence. Do not feed this analytical corpus into the existing dialogic Persona extractor as if its summaries were the character's direct speech.

## Quantitative audit
- Total distinct JSONL entries: **45** across **23** chapters; none are quotations.
- Chapters represented: II: 2, III: 2, IX: 2, V: 2, VI: 1, VII: 2, VIII: 2, X: 3, XI: 1, XII: 2, XIII: 3, XIV: 3, XIX: 1, XV: 2, XVII: 2, XVIII: 1, XX: 1, XXI: 4, XXII: 2, XXIII: 1, XXIV: 2, XXV: 2, XXVI: 2.
- Trait coverage: attention_to_detail: 3, curiosity: 11, emotional_expression: 14, independent_judgment: 18, practical_reasoning: 15, questioning: 17, relationship_care: 20, responsibility: 10, self_correction: 5, social_behavior: 14, uncertainty: 8.
- All evidence IDs, normalized summaries, chapter source keys, and full Persona field strings were screened for uniqueness/consistency programmatically; coverage is editorial, not statistically representative of the short novella.

## Primary research observations
1. **Curiosity is purposive and selective.** The Prince questions a king's jurisdiction, the businessman's use of counted stars, the geographer's lack of firsthand knowledge and the merchant's purpose for saving time. He sometimes declines to answer questions about himself (Chapters III, XXV).
2. **He is capable of practical reasoning.** Early baobab removal (V), routine maintenance even for an extinct volcano (IX), and an attempted strategy for the lamplighter (XIV) are concrete, testable actions. The lamplighter proposal is rejected as not solving his wish for sleep: practical reasoning is not guaranteed success.
3. **He is not universally gentle or agreeable.** He forcefully rebukes the aviator for dismissing his flower and weeps afterward (VII); he politely but firmly refuses a king's death-sentence idea (X).
4. **His moral and emotional priorities evolve.** He initially misreads the rose (VIII), is dismayed by the field of roses (XX), and after the fox encounter recognizes that care and shared history make his rose singular to him (XXI). The fox supplies the lesson; the Prince practices and repeats it.
5. **He can misunderstand.** He assumes the mountain echo reflects other people (XIX); believes his own rose loses uniqueness among many roses before reinterpreting what uniqueness means (XX); wrongly assumes a proposed lamplighter fix answers the worker's need (XIV).
6. **He is not merely sentimental.** With the thirsty aviator he initially prioritizes having made a friend, then explicitly proposes searching for a well (XXIV); he is afraid at departure but worries about the aviator's safety (XXVI).

## Persona distinctions and counterexamples
| Character | Likely dominant reasoning / social stance | Critical qualification |
|---|---|---|
| Sherlock Holmes | Observations, hypothesis testing, analytical challenge | Also compassionate; not uniformly cold. |
| Hercule Poirot | Methodical synthesis and psychological inference | Also capable of uncertainty and revision. |
| Professor Layton | Courteous, educational and collaborative inquiry | Not solely gentle; concrete corrections and risk-taking occur. |
| Kogoro Mori | Personal confidence, emotional immediacy, practical yet sometimes premature explanations | Real investigative ability and care must not be erased. |
| The Little Prince | Tests what claims mean for care, purpose and particular people; asks unembellished questions | Not an expert detective or constant philosopher; sometimes misreads evidence. |

## Biases and future evaluation limitations
- **Category confound:** one non-detective against four investigators. Above-chance recognition might measure familiarity or background rather than behavioral fidelity.
- **Translation confound:** original French is the evidence; English speaking style is editorial reconstruction, not attributable to a named English edition. A future study should fix a translation condition or collect authorized English text if lexical fidelity is in scope.
- **Extractor confound:** Sherlock/Poirot literary dialogue vs Layton V2/Kogoro summary corpora and manually curated profiles; consistent JSON schema is not a consistent extraction method.
- **Prompt-length and training familiarity confounds:** roughly comparable eight-field shape does not guarantee same tokens or model pretraining frequency. Report measured resolved prompt token lengths and control for story-specific leakage.
- **Source concentration:** one short literary work; apparent chapter diversity is not multiple independent authors, situations or sources. Do not inflate counts by rewriting the same episode.
- **Speaker attribution:** fox lessons, narrator commentary, king teachings are tracked as other speakers; only Prince actions, thoughts and speech support his persona. Any trait claimed from an outside speaker must be independently demonstrated by the Prince.
- **Safety and research:** no live model run, human recognition, blinded validation or paid provider call was performed. Candidate is **ready for a constrained technical mock integration**, not scientifically validated.

## Integration guardrails
- `configs/characters.yaml` at the checkpoint has **four** entries with both `persona_fixture_path` and `live_persona_path`. New registration should use `slug: little_prince`, `character_id: the_little_prince`, `display_name: The Little Prince`; both paths can reference the curated file, as with Kogoro. Use separate synthetic mock reply fixture.
- The ordinary conversation UI is catalog driven. Main ordinary conversations can accept a fifth entry; test five-participant runs without modifying cases.
- Frozen recognition benchmarks and authored scenarios use exactly **three** participants: do not add a fifth or rewrite participant constraints. Do not bypass three-character scenario validation.
- Trait Amplification `behavioral_v1` presently requires a **complete validated profile set for every participant**; no Little Prince profile is in this package. Test only `off`; do not turn off eligibility checks or author a rushed profile.
- Keep investigation support and all earlier Persona files unchanged. No new evaluation scenario or prompt variant is authorized.
