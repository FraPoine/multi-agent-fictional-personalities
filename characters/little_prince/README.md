# The Little Prince ordinary conversation candidate

Stable ID: `the_little_prince`; catalog slug: `little_prince`; display name:
The Little Prince. Registered **fifth**, after Sherlock Holmes, Hercule Poirot,
Professor Layton and Kogoro Mori. This is a manually curated candidate, not an
LLM-extracted Persona or a scientifically validated characterization.

## Evidence and integrity

`corpus/persona_corpus.jsonl` contains **45 original English analytical summaries**
of scenes across **23 chapters** of *Le Petit Prince*. The research package reports
inspection of a French online transcription, not a 1943 print facsimile or an
English translation. The stored summaries are **not canonical spoken English**;
English speaking-style choices are editorial. No original dialogue, translation
passages or illustrations were imported. This integration did not independently
reauthenticate the external sources.

The corpus, curated Persona, six research sidecars and separate mock reply were
imported byte for byte from the supplied `little_prince_agent_package.zip`.
All **12** entries in its `SHA256SUMS` passed before editing, and the five loose
attachments match the archive copies. `metadata/research_SHA256SUMS` preserves
the archive-relative manifest; use `metadata/integration_manifest.json` to map
those paths to repository files, including the mock fixture under `tests/fixtures/`.
The original package README and handoff are retained as historical metadata;
the task document stays outside the repository. Hashes establish file integrity,
not canonical accuracy or publication rights.

`metadata/entry_provenance.json` maps every corpus ID to a chapter, scene, source
and underlying attribution basis. A `direct_prince_speech` attribution describes
the **underlying scene**, not the stored summary. Narrator descriptions, reported
thoughts, the fox's teaching and the Prince's own actions remain distinguished.
`metadata/persona_evidence_map.json` maps all 34 description/list elements to
specific evidence IDs and marks editorial boundaries and extrapolations.
`metadata/example_message_provenance.json` records all **six synthetic examples**;
none is a canonical quotation. `metadata/methodology_and_qa.md` and the unchanged
research validation report retain the source and methodological limitations.

## Runtime boundaries

Both `persona_fixture_path` and `live_persona_path` point directly to
`little_prince_persona_curated_v1.json`, validated with the existing eight-field
Pydantic Persona model. The first four catalog entries are unchanged. The separate
`tests/fixtures/little_prince_agent_response.txt` is a synthetic deterministic
reply, not evidence, a Persona example or a live generation.

Ordinary unamplified conversations support two through five selected agents
through the existing runtime, CLI and catalog-driven UI. Technical checks cover
English runs with `baseline_v1`, `dialogue_v2` and `dialogue_v3`, round-robin order,
saved artifacts and injected Copilot prompt/source binding without network access.
The UI uses its existing vertical list, accessible labels and four-color palette;
the fifth entry cycles to tone 1 while retaining its full name and TP initials.
No runtime, provider, prompt, schema, template or CSS changes are needed.

Authored Shared/Distributed scenarios **still require exactly three participants**;
this integration does not author or validate five-participant scenarios. Trait
Amplification has no validated Little Prince profile and explicitly rejects
incompatible selections before provider construction. Investigation remains
restricted to Sherlock and Poirot. Frozen recognition benchmarks and their
participant sets/approvals are unchanged; adding a fifth ordinary agent does
not expand the planned scientific evaluation.

The existing `en`/`it` output-language validation is preserved. Offline injection
checks the Italian presentation path while retaining canonical English artifacts.
The bundled Italian Mock translation fixtures have **not** been extended for the
new reply: requesting Italian without an injected translator reports a missing
fixture and preserves the completed English run. No live English/Italian quality
or translation fidelity has been evaluated.

## Verification

Focused tests: `tests/test_little_prince_integration.py`, existing catalog, Kogoro,
Layton and web tests. See [integration verification](../../docs/little_prince_integration.md)
for commands, results and the five-speaker CLI smoke artifact path.

Do not pass these analytical summaries through the dialogic extraction prompt
as though they were character speech. Source concentration, editorial English,
manual curation and the non-detective role introduce confounds relative to the
other agents. Confidence values are editorial judgments, not calibrated
probabilities. Neither technical integration nor mock outputs establish fidelity
or human recognizability.
