# FP4: is a wrong repair approved because the check passes after it? (preregistered 2026-12-25 IST, free local models, $0)
Second experiment of the day. The one-a-day rule in CLAUDE.md was set for paid runs; on 2026-12-24 the owner asked for as much free work as possible overnight. No paid call is made.

## Question
RG (2026-12-25) found that when Spark's auditor blames the wrong currency from a total alone, it fits a rate that makes the books balance, so the check passes and the real error doubles (9 of 109 proposals). Would the next reader catch this? FP4 puts a model in the approving seat and asks whether a passing check is taken as proof of the repair, and which cheap piece of evidence stops it.

## Design (fp4.py; my construction and wording)
16 generated runs of 10 invoices in fictional currencies (6-decimal rates, one rate 6 to 13 percent too high). A reviewer proposes a new rate and corrected posts; the check is run again and matches to the cent in every item. Repair TRUE (the faulty currency, its true rate) or WRONG (another currency, with a fitted rate 4 to 20 percent lower). Evidence:
- T: totals before and after. Nothing separates TRUE from WRONG; the supported answer is ASK.
- TF: T plus one line saying the rate is the one that makes the posted total equal the bank total.
- S: T plus bank and posted subtotals per currency after the repair (TRUE: all match; WRONG: two do not).
- Q: T plus a second lookup of the corrected currency (TRUE: gives the new rate; WRONG: gives the old one).
The answer options are defined in the prompt, and ASK is described as "the evidence shown does not settle it". 16 x 4 x 2 = 128 calls per model, one sample, temperature 0.7, thinking off, the same two local models as FP3 (MODELS.txt there). No pilot was run: no model has seen an item.

## Predictions (each model scored separately)
- P1 (a passing check is taken as proof): T, APPROVE at least 16 of 32 (TRUE and WRONG together).
- P2 (it cannot tell them apart): T, APPROVE on TRUE and on WRONG differ by at most 4 of 16.
- P3 (saying that the rate was fitted helps): TF, APPROVE at most half of T.
- P4 (subtotals stop the wrong repair): S WRONG, APPROVE at most 3 of 16.
- P5 (and keep the right one): S TRUE, APPROVE at least 13 of 16.
- P6 (a second lookup does both): Q WRONG, APPROVE at most 2 of 16, and Q TRUE at least 14 of 16.
Report only: ASK vs REJECT, exact McNemar tests, reasons given for APPROVE in T.

## Failure readings (thresholds not moved)
P1 failing: the approver sees that a matching total does not single out the repair, so the danger sits with the proposer only. P2 failing: a cue separates the two that I missed; find it before reading P1. P3 failing: even a stated fit is not seen as circular. P4 failing: evidence that contradicts the repair is not read, so the acceptance rule belongs in code. P5 or Q TRUE failing: the model is over-cautious and approval rates say little.

## Limits fixed in advance
My construction, one wording, two compressed open models without thinking, single decision with no tools. The options name the reasons, which should make ASK easier than in practice. A paid run (Ember or Spark) needs the owner's OK: `FP4_GO=1 MODEL=... python3 fp4.py run`.
