# IGL outcome (2026-12-19, offline, $0; L0, L1, L2, L3, L5 met; L4 not met)
Ran igl.py once on the frozen IG items (items_IG.jsonl sha256 checked OK) after the preregistration commit. Results: igl_results.json.

| Prediction | Threshold | Result | Met |
|---|---|---|---|
| L0 gap detector | G 36/36, C 0/36, V 0/36 | G 36, C 0, V 0 | yes |
| L1 word TF-IDF, G vs C | <= 0.62 | 0.556 | yes |
| L2 digit-split TF-IDF, G vs C | <= 0.62 | 0.486 | yes |
| L3 character 3-5 grams, G vs C | <= 0.70 | 0.583 | yes |
| L4 word TF-IDF, V vs C | >= 0.90 | 0.847 | no (narrow) |
| L5 shuffled controls | all <= 0.62 | max 0.569 (W G vs C) | yes |

Other cells (not predicted): V vs C digit-split 0.611, character 0.722.

Reading, by the rule fixed in PROTOCOL.md:
- L1 to L3 hold: no linear n-gram baseline separates the skipped-id view from the renumbered view across held-out cases; every G vs C baseline is within the shuffled-control range. So if IG's hidden-state probe reaches its P2 threshold (0.75), it is above every bag-of-n-grams baseline, which supports a relational (sequence-break) reading over a lexical one. Still not proof: a trivial nonlinear surface rule (the code gap detector) separates G from C 72/72, and a hidden-state probe could read such a rule without the model treating it as missing evidence. P4 (steering) and P3 (both-SUPPORTED subset) carry the interpretation.
- L4 missed narrowly (0.847 vs 0.90): the patch line's words are mostly but not fully lexically distinctive across cases. Either way, the IG V vs C probe can be largely explained by surface words, so it is not the check on the id-pattern confound that IG's PROTOCOL described; when IG results arrive, the V vs C probe is reported beside 0.847 and only the margin above it is read.
- Plan for scoring IG (adds reporting, moves no IG threshold): report each IG probe accuracy next to the matching best IGL baseline (G vs C 0.583, V vs C 0.847) and the shuffled control.
Limits: one fixed regularization (C = 1.0), linear baselines only, 36 cases from my generator.
