# The Little Prince — research package for a fifth conversation agent

**Status:** Manually curated **research candidate**, ready for separate **technical mock integration**, NOT tested for recognizability or validated English lexical fidelity.

**Identity:** `the_little_prince` / `The Little Prince` / `little_prince`.

**Source:** Only *Le Petit Prince* (Antoine de Saint-Exupéry, 1943). A French digital transcription was inspected; chapters in corpus are individually documented. Neither French original text nor English translation passages appear in this bundle.

## Files
- `corpus/persona_corpus.jsonl` — 45 original English evidence summaries; **not spoken lines**.
- `little_prince_persona_curated_v1.json` — eight-field manually curated Persona for current Pydantic contract.
- `metadata/source_inventory.json` — seven source inventory entries; five pages directly opened and two known only from indexed search summaries.
- `metadata/entry_provenance.json` — each of 45 records has chapter/scene/speaker-attribution reference.
- `metadata/persona_evidence_map.json` — maps each actual Persona field/element to evidence and notes unsupported extrapolation.
- `metadata/example_message_provenance.json` — six newly written fictional situation examples, no canonical quotations.
- `metadata/methodology_and_qa.md` — coverage, methodological mismatches, counterexamples and limits.
- `fixtures/little_prince_agent_response.txt` — synthetic offline reply.
- `integration_handoff.md` — minimal integration plan respecting scenarios and amplification.
- `metadata/validation_report.json` — exact structural checks and remaining unvalidated claims.
- `SHA256SUMS` — SHA-256 digest manifest of all other package files.

## Evidence limitations
- Editorial confidence is not an empirically calibrated probability.
- The text inspected is an Australian online transcription of the French work, not a facsimile of the 1943 first printing.
- The target runtime language is English. No English edition was independently verified for textual style or lexical identity; runtime phrasings are editorial English choices.
- No copyrighted full book, translation, illustration or original dialogue is redistributed.
- The book's public-domain status is jurisdiction-dependent; do not assume public hosting means unrestricted rights everywhere.
- Scenes are not independent samples; many chapters recur around the same relationships.
- `SHA256SUMS` proves integrity of this research archive, not canonical accuracy or publication rights.

## Recommended action
Proceed only to technical five-character **unamplified ordinary conversation** integration and mock verification. Treat characterization as a candidate; analyze actual dialogue outputs before recognition study.
