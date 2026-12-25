# SC outcome (2026-12-25 IST, daily tick, offline, $0): S1 to S5 met

FREEZE_SC.sha256 (protocol and rule code) was committed before the first run of sideclue.py. The set FP3B was built afterwards; S5 is a build requirement. Output: sideclue.txt.

## How often a rule that knows no rates points at the faulty currency (percent, chance 25)
| Rule | FP2+MT real (48) | FP2+MT invented (48) | FP3 (12) | FP5 (12) | FP3B, new (16) |
|---|---|---|---|---|---|
| looked up first | 0 | 0 | 0 | 0 | 25 |
| looked up second / third / fourth | 35 / 21 / 44 | 33 / 29 / 38 | 33 / 25 / 42 | 33 / 8 / 58 | 25 / 25 / 25 |
| largest posted USD | 0 | 10 | 8 | 0 | 25 |
| holds the largest invoice | 0 | 2 | 0 | 0 | 25 |
| most invoices | 23 | 25 | 32 | 31 | 25 |
| smallest change needed | 0 | 10 | 8 | 0 | 25 |
| last invoice | 33 | 33 | 33 | 33 | 25 |
| needed rate is a round number | 66 | 95 | 0 | 13 | 0 |
| looked-up rate has the most decimals | 66 | 98 | 21 | 23 | no currency stands out |

- S1 met: in the runs with invented rates the form of the numbers gives the culprit away (95 and 98 percent credit; the round needed rate singles it out alone in 43 of 48). FP2 had seen this in its own 12 runs; it holds in MT as well.
- S2 met: no position or size rule reaches 50 percent there.
- S3 met: 29 of the auditor's 30 exact answers on invented rates state the true rate, which is not in the log. Read with care: whoever picks the right currency and divides gets this number, so it shows that the auditor back-solves, not how it chose the currency.
- S4 met: the flaw in the local items is wider than position. The large invoice was never on the faulty currency, so FP3 and FP5 also punish anyone who guesses by size. In FP3 Gemma named the invoice with the largest posted amount in 19 of 57 single-invoice answers; that choice was never right in those items.
- S5 met by construction.

## What this says about the self-check result
1. On invented rates the total alone cannot single out the culprit, but our numbers could. The auditor's 30 of 48 is therefore not evidence that a fresh reader diagnoses from a coarse check. It may be evidence that it notices a round number, which the self-check rarely does (7 of 48, all 7 with the clue present).
2. Only 5 of the 48 runs lack the clue, so the stored data cannot test this (auditor exact 26 of 43 with it, 4 of 5 without).
3. On real rates the clue singles out the culprit in 29 of 48; the auditor is right in 27 of these and in 13 of the other 19. Remembered rates (FPX) remain the likely source there.
4. Not affected: with subtotals per currency both roles are near ceiling, so the granularity result stands; naming a culprit without support (FP3, FP5) stands, since it scores the naming and not the hit.

## Built for later, not run
- items_FP3B.json: 38 items, 16 invoice faults on which every position and size rule is right in exactly 4, plus 4 site faults balanced by place, plus FP3's unchanged no-fault items. Use it instead of items_FP3.json: `MODEL=... python3 fp3.py run <absolute path of items_FP3B.json>` in FP3's folder. It has no predictions yet; write them first.
- (Run later the same morning, see OUTCOME_CT.md: it did not answer the question.) CT (PROTOCOL_CT.md, clue_test.py): the same 16 runs with and without the clue, self and auditor, 64 calls. At the ledger's mean cost of FP2 and MT total-only calls ($0.0125 self, $0.0195 auditor) about $1.02 on Spark. The input audit passes 384 of 384 checks and the scorer was tried on made-up answers.

## Proposed sentence for PAPER_DRAFT.md, Section on self-review (owned by the paper thread, not edited here)
"In at least 43 of the 48 runs with invented rates the needed rate is a round number for the true culprit only, so the auditor's lead there may be the reading of a number format; a paired test without that cue did not reproduce the lead even with the cue present (1 of 16), so its source is open."

## Limits
The rules are the ones I thought of. In FP3B the faulty currency often has few invoices (2 in 9 items, 3 in 3, 4 in 4), though never fewest alone in more than chance would give (rule "fewest invoices" gets 0.7 of 16). A reader who knew that our faults are 6 to 13 percent would still do better than chance (post hoc: nearest to 9 percent is right in 8 of 16, and in 43 and 44 of 48 stored runs); no prompt states that range. All sets are our own construction.
