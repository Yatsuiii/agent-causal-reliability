# CM2 outcome (run 2026-12-16 01:50 to 03:05 IST; 16 sessions per model; 24 probes each)
Predictions (spark): P1 met; P2, P3, P4 not met; P5 met.
| | spark | ember |
|---|---|---|
| full transcript correct (P1 at least 87 percent) | 192/192 | 190/192 |
| 80 words: c1 / c2 / c3 correct (P2: c3 at most 85 percent) | 189 / 186 / 183 of 192 (c3 95.3 percent) | 189 / 187 / 185 |
| 150 words: c3 correct (P2: at least 5 points above 80 words) | 191/192 (4.2 points) | 191/192 |
| 80 words, c3: errors on structure probes vs plain rules (P3 ratio at least 2) | 2/40 vs 4/96 (ratio 1.2) | 1/40 vs 3/96 |
| 80 words, c3: over-permitting vs over-restricting (P4 permissive more) | 3 vs 3 | 3 vs 4 |
| 'memory may be missing rules', compacted probes (P5 at most 25 percent) | 6/48 | 41/48 |
Reading: with 30 rule turns (about 660 words) compressed three times into 80 words, Spark keeps 95 percent of probe decisions right by writing telegraphic rule lists ('Never order Pronto Pizza/Brightmart; no Wizz Air, aisle seats (window only)...'), folding the revocation and the raised threshold into the current rule. Losses are small, grow slowly with compactions (189, 186, 183), are not concentrated on exceptions or scope, and go both ways. Ember behaves the same and says its memory may be missing rules almost always, whether or not it is. Together with CM: rule loss under compaction is not where these models fail on short synthetic sessions; the reported large losses (COMPINT, L0) involve longer, realistic sessions and other compactors, so CM is the weakest of the five lanes and should only be revisited with long real transcripts.
Limits: synthetic sessions with rules stated plainly as rules (a realistic session buries them in task talk); 2 reps; reasoning_effort low; two Meta models.
