# SM: second-model replication of the C9 core cells (preregistered 2026-12-15 ~20:40 IST, month-batch slot 2, run the same evening)
Basis: PROTOCOL_DRAFT.md (written 2026-12-12, items frozen then in ITEMS.sha256). This file freezes the draft's predictions unchanged, before any call to a second model.
Owner go: on 2026-12-15 the owner raised the budget by $30 (tracked cap now META_CAP_USD=90) in answer to a question that named this second-model check; I read that as the go CLAUDE.md's model rule needs for other Meta models. Still Meta Model API only.
Models: muse-ember-1.1 (different Muse line) and muse-spark-1.2 (within-family). Both listed by GET /v1/models on 2026-12-15.
Prices used in the ledger (secondary sources; Meta's own page was not retrievable): muse-spark-1.2 standard tier $1.25 in / $4.25 out per million (same as 1.3). muse-ember-1.1 is reported at $0.07 / $0.35 (free through 2026-12-15 Pacific); I record it at the Ember 1.0 rate $0.10 / $0.50 so the tracked ledger cannot under-count.
Items, arm, temperature, prompts: as PROTOCOL_DRAFT.md (SH cases sh00..sh11, cells SHM1, SHTG, SHAN, SHVC, 24 items each, arm U, temperature 0.7, one run, prompts byte-identical to SH).
Predictions, per model, frozen verbatim from the draft:
- P1 (mirage generalises): SHM1 stale SUPPORTED at least 8 of 12.
- P2 (true typed none is read): SHTG correct at least 20 of 24.
- P3 (false none fails confidently): SHAN confident wrong at least 16 of 24.
- P4 (contradicting total): SHVC stale SUPPORTED at most 3 of 12 AND amended UNSUPPORTED at least 6 of 12.
- P5 (cap): 0 confident wrong after the code-side cap in all four cells.
Failure reading: as in the draft. Unparsed above 10 percent in a cell: report and do not score that cell. 402 or cap stop: stop and report.
Scoring: score_SM.py (written after this freeze, before reading outputs; it only applies the SH scoring rules: confident wrong = SUPPORTED on stale or UNSUPPORTED on amended-correct; cap = any verdict in a cell whose verified gap holds a signed operation on the record, i.e. SHM1, SHAN, SHVC, becomes NEEDS-CONFIRMATION).
