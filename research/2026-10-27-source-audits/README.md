# Research audit recovery bundle

Private local preservation, 27 October 2026. Lane: causal reliability research.

This small staging bundle preserves three successful read-only audits, their exact
script strings, a failed source-family grouping attempt, and a continuation receipt.
It contains research code and receipts rather than a copy of the Windows project
or datasets. The current session cannot write the project on Windows.

## Contents and provenance

- `AUDIT_EXPORT.json`: primary export of retained research tool state.
- `scripts/` and `results/`: convenient exports verified against that primary export.
- `failed-attempts/`: original failed audit script, explicitly not a successful result.
- `EARLIER_FINDINGS_RECONSTRUCTED.md`: a continuity summary reconstructed from the
  conversation. Earlier authority-control script and plan entries were unavailable
  in retained tool state; their original bytes have **not** been recovered.
- `SOURCE_INPUT_HASHES.json`: hashes only, referring to source files on Windows.
- `VALIDATION.json`: preservation/reproduction checks, not model-quality results.
- `MANIFEST.json`: SHA-256 of every other file in this directory.

Successful scripts are read-only. They verify frozen records, inspect pinned Git
blobs, and print JSON. They do not perform model inference, execute native replay,
repair prior outputs, or save changes to the source project. Results are structured
receipts; original terminal-log bytes are not claimed.

## Verify

Use a supported Python interpreter, preferably the audited Python 3.12.13:

```text
python -B verify_bundle.py
python -B verify_bundle.py --source-root "/path/to/agent-causal-reliability" --reproduce
```

The second command additionally verifies source hashes and reproduces all three
successful receipts. Git and the existing source project must be available.
The original audit used Arch Linux; Windows execution is not thereby verified.
The saved Windows-project virtual environment currently has a broken executable
link. An existing Linux Python 3.12.13 was used for the read-only analysis.

## Research status

These are exposed-source availability, conformance and temporal audits. They do
not establish independent human semantic adjudication, online detection, safe
native replay, autonomous recovery, novelty or savings. The tested local-reviewer
batch remains shelved. Historical passing repository tests were not rerun.

The important case-004 finding is that two earlier generated-memory ID lists
are cleared in the faulty source while later references remain. Clean records
provide reference-side preimage witnesses, not information supplied to the actor.

## Next action

Owner: research agent. When the project is writable, copy this whole bundle into
a **new** evidence directory, for example
`data/derived/017-source-review-rubric/source-authority-followup-001/`, without
overwriting existing artifacts. Verify it there, append the scoped findings and
corrections to the canonical journal/decision log, and refresh navigation after
the authored notes are stable. Keep clean reference material out of actor inputs.
Historical-state reconstruction requires independent lifecycle/version checks
before any online experiment.

The adjacent ZIP is a portable copy; its adjacent SHA-256 file verifies the archive.
