# The Little Prince: fifth ordinary conversation agent

Integration date: 2026-12-25. Starting HEAD:
`826cb5a19e3c0cbc406d50e63520a24d908a2fd0`. The working tree was clean at the
start. No commit or provider/network request was made for this task.

## Imported candidate and design

The supplied `little_prince_agent_package.zip` has SHA-256
`ffee3133f3aadc6631a2c21d0da49a06332f6c065fd3bf6490e46d422b84642a`.
All 12 entries in its `SHA256SUMS` verified before editing; all five loose
attachments match their archive copies. Imported research files and the Mock
reply retain their exact bytes. The [integration manifest](../characters/little_prince/metadata/integration_manifest.json)
records archive/source hashes, repository paths, included IDs and scope notes.
The archived validation report is the research worker's historical report,
not an assertion that this integration independently verified external sources.

The existing catalog registers `slug=little_prince`,
`character_id=the_little_prince`, `display_name=The Little Prince` fifth, after the
original four. Both Persona paths point to the curated V1 file, validated by the
unchanged eight-field Persona schema. The original four catalog entries remain
byte-for-byte intact; their assets are unchanged. The separate synthetic reply
fixture lives under `tests/fixtures/`.

Only data/configuration, documentation and tests changed. The existing runtime
and provider injection boundary handle the new agent. UI labels/checkboxes and
message identity come from the catalog. Its vertical character list accommodates
the fifth entry, and the existing four-color palette cycles back to tone 1;
full name and TP initials remain visible. No template/CSS changes were necessary.

The [candidate README](../characters/little_prince/README.md) explains why **45
original English analytical summaries of French scene evidence** cannot establish
canonical spoken English. All **six Persona examples** are synthetic. Provenance
covers 45 unique entries, 23 chapters, seven source records (five reported as
opened by the researcher), 11 trait labels and all 34 Persona description/list
elements. Attribution bases describe underlying Prince speech/actions/thoughts,
not quotations in the summaries. The fox/narrator are not silently treated as
the Prince. English choices and confidence ratings are editorial; technical
checks do not validate literary fidelity, live quality or human recognizability.

## Offline checks

New focused checks in `tests/test_little_prince_integration.py` cover:

- Exact current-schema identity, synthetic examples, manifest/import integrity,
  seven-field corpus records, source/provenance completeness and full-string
  Persona evidence mapping.
- Canonical catalog order and paths; two- and five-agent Mock round-robin for
  `baseline_v1`, `dialogue_v2` and `dialogue_v3`, with two full speaker cycles,
  canonical JSON/JSONL consistency and exact rendered transcripts.
- Five-agent injected-Copilot prompt binding for all three variants, including
  every Persona field and the raw source-byte fingerprint. Internet sockets
  are blocked in these tests; no actual Copilot provider is constructed.
- Scenario participant-count rejection, missing amplification-profile rejection
  before provider construction, unsupported investigation selection, accessible
  fifth-character web controls and two-/five-agent web submissions.
- Existing `en`/`it` validation and Italian presentation with an injected offline
  translator, preserving canonical English messages and matching message IDs.
  The existing bundled Italian Mock fixtures do not cover the new synthetic
  reply: that path fails explicitly and retains English artifacts. No translation
  fixture or translation implementation was extended.

Existing catalog, Kogoro and web expectations were adjusted for a fifth catalog
entry and the existing cyclic palette; existing four-character coverage remains.
The historical Layton V2 catalog check still compares the original four entries
against its unchanged manifest, without treating a later appended candidate as
a change to those historical entries.
Focused command:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/test_little_prince_integration.py tests/test_character_catalog.py \
  tests/test_kogoro_integration.py tests/test_layton_integration.py \
  tests/test_layton_v2.py tests/test_web_app.py --tb=short
```

Result: **183 passed in 11.41s**. Full regression command:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q --tb=short
```

Result: **2183 passed in 63.28s**, with no failures, skips or warnings reported.
`git diff --check` and local documentation-link checks pass. The first complete
regression identified the obsolete four-entry-only assumption in the historical
Layton V2 test; the adjusted test retains its original-entry integrity assertions,
and the complete suite above was rerun successfully. No old Persona, research
sidecar, runtime, prompt, scenario, investigation or benchmark file was changed.

## Five-speaker CLI smoke

An unused temporary output directory was created, then the existing CLI ran:

```bash
PYTHONPATH=src .venv/bin/python scripts/run_conversation.py \
  --characters sherlock poirot layton kogoro little_prince \
  --topic "A valuable document disappeared from a locked room." \
  --turn-count 5 --provider mock --seed 42 --output-language en \
  --output-root /tmp/little-prince-smoke.ZsM9K3 \
  --run-id little-prince-five-agent-smoke
```

Result: completed, five messages, seed 42, amplification off, no scenario.
Exact speaker order: `sherlock_holmes`, `hercule_poirot`, `professor_layton`,
`kogoro_mouri`, `the_little_prince`. The run contains only `run.json`,
`messages.jsonl` and `transcript.md`; the saved reader and exact rendered-transcript
comparison both pass. Artifact-set fingerprint:
`f1a4009fb48517f75d5c4c411165f03ee45a645f6780dd89401c542413fdab0c`.
Artifacts are local temporary files, not committed research results:

`/tmp/little-prince-smoke.ZsM9K3/conversations/runs/little-prince-five-agent-smoke/`

This path records the actual smoke run, not a command to overwrite it. Choose a
fresh temporary output directory for another smoke run. The two-cycle tests
separately check wraparound; this five-turn run checks the requested five speakers.

## Unchanged boundaries

Authored Shared/Distributed scenarios retain their **exactly-three-participants**
contract across all three prompt variants. No five-agent scenario is synthesized
or silently substituted. Trait Amplification has no validated fifth profile;
incompatible selections fail explicitly, without fallback or provider construction.
The Little Prince remains unsupported/disabled for investigations through the
existing investigator whitelist. Runtime investigation files were not edited.

Frozen rater benchmarks, source approvals and planned scientific participant sets
were not changed. The new ordinary catalog member does not authorize a fifth
scientific study participant. No live model call, conversation regeneration,
English/Italian quality assessment or human-study claim follows from these checks.
