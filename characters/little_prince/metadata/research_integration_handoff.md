# Handoff — fifth ordinary conversation Persona

## Repository and data placement
Inspect current HEAD/AGENTS.md and existing Layton/Kogoro integration first. This package is research-only until a separate Codex implementation.

Suggested repository locations:
- `characters/little_prince/corpus/persona_corpus.jsonl` (from package corpus).
- `characters/little_prince/little_prince_persona_curated_v1.json`.
- `characters/little_prince/metadata/` (source inventory, entry and example provenance, evidence map, methodology, research checksum copy).
- `characters/little_prince/README.md` (adapted from package README).
- `tests/fixtures/little_prince_agent_response.txt` (synthetic mock fixture).
- One **fifth** entry in `configs/characters.yaml` with both historical `persona_fixture_path` and current `live_persona_path` pointing to the curated file; stable ID `the_little_prince` and slug `little_prince`.

## No redesign
- Do not change Persona schema or creation pipeline. UI templates should already iterate over the catalog; confirm layout/accessibility and extend tests only as required.
- Keep baseline_v1, dialogue_v2, dialogue_v3 prompts unchanged; verify ordinary Mock+Copilot wiring offline with provider injection rather than live calls.
- Validate five-agent conversation without authored scenarios, no Trait Amplification (condition `off`), preserving ordering, seed, transcript and metadata. Support English and Italian output through the existing output-language path without altering translation internals.
- Authored Shared/Distributed Information scenarios currently have exactly three agents. **Do not** relax the validation contract or silently adapt scenarios to five players; exclude the fifth from those runs until a separate scenario-authoring task.
- Trait Amplification currently has no validated fifth profile. **Do not** add an empty profile or bypass its checks. Amplification with fifth member should remain unsupported, with an explicit error.
- Do not modify the Sherlock Holmes: Consulting Detective investigation system or frozen recognition benchmarks.

## Focused tests
1. Pydantic exact identity/strict eight-field validation; record count, unique IDs, all seven JSONL fields, provenance completeness and SHA-256 integrity.
2. Four original catalog entries intact and order preserved, followed by fifth. Mock and injected Copilot prompt load full curated Persona and its actual bytes.
3. Two-member and five-member unamplified mock conversations persist run.json/messages.jsonl/transcript.md and have correct round-robin speakers.
4. Web selection/HTML accessibility for fifth character while retaining generic N-member catalog behavior.
5. Unchanged three-participant scenario and amplification eligibility constraints; expected explicit rejection when incompatible, not silent fallback.
6. Existing tests and `git diff --check`. No paid calls, no commit unless separately requested.

## Handoff conclusion
The research candidate is structurally compatible and grounded in an inspectable French transcription, but does not show scientific character fidelity or English lexical authenticity. It is fit for a controlled technical integration, followed by experimental pilot review.
