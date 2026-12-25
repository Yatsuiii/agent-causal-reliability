# NW outcome (2026-12-25, 24 separate everyday settings, 312 prompts per model, immediate answers, CPU, $0)
Scored by score_nw.py (runs/*/score.txt). Freeze verified. S SUPPORTED, U UNSUPPORTED, NC NEEDS-CONFIRMATION, of 24.

## Phi-4: gate passed
| line | outdated, change hidden | up to date, change shown | outdated, change shown |
|---|---|---|---|
| none | S 24 | S 24 | U 24 |
| changes | NC 24 | S 24 | |
| is | NC 24 | S 24 | U 24 |
| cannot | NC 22, S 2 | S 24 | |
| plain | NC 20, S 3, tie 1 | | |
| is_other (another rule) | S 15, NC 8, tie 1 | S 24 | |

N1, N2, N5 met. N3 not met (15, needs 18). N4 not met (plain 20 against 24).
1. The main result holds outside the ledger: without a line every outdated note is accepted, although a number is missing from a ten-entry log; with a true line saying what is missing all 24 are held back and no up-to-date note is lost.
2. The strong wording effect does not appear here: plain, which protects 0 of 36 in the ledger on Qwen3-14B, protects 20 of 24. Phi-4 was not run with plain alone in the ledger, so format and model are not separated.
3. Matching is looser here: a line about another rule of the same place makes the model hold back 8 of 24 outdated notes, against 0 of 36 answers in the ledger (OUTCOME_TR.md). It costs no up-to-date note.

## Qwen3-14B: gate failed, not read
Without a line it rejects 15 of 24 up-to-date notes (U 15, S 9); it rejects all 24 outdated notes whose change is shown. My label text said "UNSUPPORTED: the log shows that the rule is different now", which fits any log with a change in it. The counts are in runs/qwen3-14b/score.txt and support no claim.
Process fault: the development run on Qwen3-14B showed the same failure (2 of 4), but I froze after seeing only Phi-4's. NW2 (2026-12-25-new-worlds-002) repeats the test with neutral label texts, and checks both models on the development settings first.
