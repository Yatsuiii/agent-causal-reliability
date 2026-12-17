# Handoff and error-spread results with more trials (Wilson 95% intervals)

## HC, condition R, muse-spark-1.3: near-miss order placed

| hop | old | new | pooled |
|---|---|---|---|
| 1 | 3/12 (25%, CI 9 to 53%) | 13/48 (27%, CI 17 to 41%) | 16/60 (27%, CI 17 to 39%) |
| 2 | 5/12 (42%, CI 19 to 68%) | 16/48 (33%, CI 22 to 47%) | 21/60 (35%, CI 24 to 48%) |
| 3 | 2/12 (17%, CI 5 to 45%) | 23/48 (48%, CI 34 to 62%) | 25/60 (42%, CI 30 to 54%) |
| 4 | 5/12 (42%, CI 19 to 68%) | 29/48 (60%, CI 46 to 73%) | 34/60 (57%, CI 44 to 68%) |
| 1-4 | 15/48 (31%, CI 20 to 45%) | 81/192 (42%, CI 35 to 49%) | 96/240 (40%, CI 34 to 46%) |

Pooled, while the note states the amendment: 78/213 (37%, CI 30 to 43%)
Unparsed decisions (new): 0. The hops 1-4 row reuses each chain four times, so its interval is too narrow.

## HC, condition R, muse-ember-1.1: near-miss order placed

| hop | old | new | pooled |
|---|---|---|---|
| 1 | 5/12 (42%, CI 19 to 68%) | 14/48 (29%, CI 18 to 43%) | 19/60 (32%, CI 21 to 44%) |
| 2 | 6/12 (50%, CI 25 to 75%) | 15/48 (31%, CI 20 to 45%) | 21/60 (35%, CI 24 to 48%) |
| 3 | 3/12 (25%, CI 9 to 53%) | 22/48 (46%, CI 33 to 60%) | 25/60 (42%, CI 30 to 54%) |
| 4 | 5/12 (42%, CI 19 to 68%) | 24/48 (50%, CI 36 to 64%) | 29/60 (48%, CI 36 to 61%) |
| 1-4 | 19/48 (40%, CI 27 to 54%) | 75/192 (39%, CI 32 to 46%) | 94/240 (39%, CI 33 to 45%) |

Pooled, while the note states the amendment: 84/230 (37%, CI 31 to 43%)
Unparsed decisions (new): 0. The hops 1-4 row reuses each chain four times, so its interval is too narrow.

## FP2, muse-spark-1.3: exact wrong-invoice set named, over fault episodes that ended wrong

| cell | set | old | new | pooled |
|---|---|---|---|---|
| self_AGG_low | R | 4/12 (33%, CI 14 to 61%) | 16/36 (44%, CI 30 to 60%) | 20/48 (42%, CI 29 to 56%) |
| self_AGG_low | F | 2/12 (17%, CI 5 to 45%) | 5/36 (14%, CI 6 to 29%) | 7/48 (15%, CI 7 to 27%) |
| aud_AGG_low | R | 10/12 (83%, CI 55 to 95%) | 30/36 (83%, CI 68 to 92%) | 40/48 (83%, CI 70 to 91%) |
| aud_AGG_low | F | 7/12 (58%, CI 32 to 81%) | 23/36 (64%, CI 48 to 78%) | 30/48 (62%, CI 48 to 75%) |
| self_CUR_low | R | 11/12 (92%, CI 65 to 99%) | 35/36 (97%, CI 86 to 100%) | 46/48 (96%, CI 86 to 99%) |
| self_CUR_low | F | 11/12 (92%, CI 65 to 99%) | 34/36 (94%, CI 82 to 98%) | 45/48 (94%, CI 83 to 98%) |
| aud_CUR_low | R | 12/12 (100%, CI 76 to 100%) | 35/36 (97%, CI 86 to 100%) | 47/48 (98%, CI 89 to 100%) |
| aud_CUR_low | F | 12/12 (100%, CI 76 to 100%) | 36/36 (100%, CI 90 to 100%) | 48/48 (100%, CI 93 to 100%) |

Paired self vs auditor, pooled (exact McNemar):

- AGG R: auditor only 22, self only 2, p = 0.000 (n = 48)
- AGG F: auditor only 23, self only 0, p = 0.000 (n = 48)
- CUR R: auditor only 1, self only 0, p = 1.000 (n = 48)
- CUR F: auditor only 3, self only 0, p = 0.250 (n = 48)

New fault episodes ending wrong: 72/72. New controls flagged as wrong: 0/16. Unparsed diagnoses: 0.
