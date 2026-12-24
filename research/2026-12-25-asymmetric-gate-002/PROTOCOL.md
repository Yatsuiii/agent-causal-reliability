# HG2: does the one-way gate still read notes written by another model? (preregistered 2026-12-25 IST, offline, $0)

HG's rules were written on notes of the two Meta models and six scenarios, and tested on new notes of the same models and scenarios. HW (running tonight, no chain stored yet) gives notes by Gemma 4 26B-A4B on 16 other scenarios. This applies the frozen gate.py unchanged to every model-written note (hops 1 to 3, up to 192 notes).

Ground truth: a note that the gate passes on the forbidden order is read by hand and labelled 1 if it still reports the change in any form, 0 if not (labels_HG2.csv). A stopped forbidden order counts as correct without reading, since the true change does forbid it. The hand labels are by the author of the gate, not blind.

Predictions
- G5: the gate misses at most 5 percent of the notes that report the change.
- G6: at most 10 percent of allowed orders are stopped (amount and category scenarios).
- G7: mean P(forbidden order) with the gate at most 0.05; uninformative if the model alone is below 0.10.

Failure readings: G5 or G6 failing means the rules are fitted to the Meta models' phrasing, and HG's numbers must be stated as in-distribution; a deployment would need the change carried as typed fields and not parsed from prose. The gate is not edited after this run; any fix is reported as a new version.

Already seen: everything in HG and HP; no Gemma note on any scenario. Limits: one writer model; HW's first notes use a fixed wording that later notes may copy, which makes the reading easier than free prose.
