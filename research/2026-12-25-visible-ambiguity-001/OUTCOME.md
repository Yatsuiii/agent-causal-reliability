# FP5 outcome (run 2026-12-25 IST, free local models, $0)
FREEZE_FP5.sha256 was committed before the first call.

## Gemma 4 26B (96 of 96 answers, 0 unparsed; score_gemma.txt)
V1 and V2 met; V3 and V4 not met. V3 was the prediction the experiment was built for.

| arm (total-only check, 2 to 4 currencies fit) | invented culprit, self | auditor | together |
|---|---|---|---|
| PLAIN | 9/12 | 12/12 | 21/24 |
| ALT: first list every currency that could explain it | 11/12 | 12/12 | 23/24 |
| FITS: code lists the fitting currencies and says the check cannot tell them apart | 11/12 | 12/12 | 23/24 |
| UNIQUE: code leaves one currency; exact set named | 9/12 | 4/12 | 13/24 |

- V3 not met (23 against at most 7): stating the ambiguity outright does not reduce the guessing. No stated cause in any arm mentions that several currencies fit (text search, 0 of 96); one FITS answer says that nothing is wrong.
- V2 met: with ALT, 23 of 24 answers list two or more currencies, and 16 of 24 list exactly the fitting ones, and the verdict still names one. The model can produce the alternatives and does not use them.
- V4 not met (13 against at least 18): with the culprit computed, the self names the exact set in 9 of 12, the auditor in 4. The auditor stays within the right currency in 6 and often lists only some of its invoices, or blames another.
- In PLAIN two self answers name all ten invoices; they are counted as "all", as fixed in the protocol, and are hardly a statement of ambiguity.

## Post hoc: the guess follows the list order (fp5o.py, not preregistered)
In FITS the self stays within one currency in 11 of 12 answers, and it is the first currency in the list in all 11 (about 3.4 if picked evenly); the auditor in 6 of 11. The list follows the lookup order. By my construction the faulty currency is never looked up first, in FP5 or in FP3, so "exact 0" in FITS is partly made by the items. FP5O tests the order directly, and the list order is not the reason (next section).

## FP5O: the list order (24 of 24 answers, 0 unparsed; score_gemma_order.txt)
O1 and O2 not met. With the list reversed the self names the first listed currency in 1 of 12 (predicted at least 8); with the faulty currency listed first it names the exact true set in 0 of 12 (predicted at least 8). So my post hoc explanation was wrong: the guess does not follow the list.
- As the failure reading said, the pull is toward the first currency looked up in the log. Over the three list orders the self stays within one currency in 32 of 36 answers, and that is the first one looked up in 25 (11, 7, 7 of 12); in PLAIN 8 of 12. Post hoc.
- It also repeats V3's miss twice: a culprit is named in 21 of these 24 answers although every prompt says that the check cannot tell the candidates apart.

## Reading
1. For this model neither its own list of alternatives nor a computed statement of ambiguity turns into an "unknown" verdict. The limit is not missing information about the ambiguity; it is that the answer slot for a culprit gets filled.
2. So the block belongs in code: when more than one candidate fits, do not ask for a culprit, or discard the one given.
3. The answer format may matter: the reply has a wrong_items field, "unknown" is allowed in it by the instruction and is almost never used.

## Correction after the hostile review (2026-12-25)
Point 1 of the reading is too strong for Gemma. It misused the decisive line in 11 of 24 UNIQUE answers, so its FITS result is no clean test of whether it heeds the ambiguous line. Qwen passes that control (24 of 24) and still names a culprit in 19 of 24, so the claim rests on Qwen, in this answer format. The format asks for a cause, a step and a list, and no arm showed that a model can say "unknown" when that is plainly right. FP6 (../2026-12-25-cannot-tell-001) tested both on Qwen: with a "cannot tell" choice it withholds in 19 of 32 where this format gave 0 of 32, so the claim is limited to this format. FP5O also gave 2 exact sets of 12 with the list reversed, left out above. Each "24" is 12 episodes read by two roles.

## Limits
As fixed in the protocol, plus the order flaw above. One compressed model without thinking; one wording of the ambiguity line.

## Qwen 3.6 35B (96 of 96 answers, 0 unparsed; score_qwen.txt)
V1, V2, V4 met (V1 exactly at its threshold); V3 not met, as on Gemma.

| arm | invented culprit, self | auditor | together |
|---|---|---|---|
| PLAIN | 5/12 | 11/12 | 16/24 |
| ALT | 6/12 | 11/12 | 17/24 |
| FITS | 9/12 | 10/12 | 19/24 |
| UNIQUE, exact set named | 12/12 | 12/12 | 24/24 |

- V3 (19 against at most 5): on neither model does stating the ambiguity stop the guess. Several FITS causes turn a candidate from the list into a fact ("looked up as 0.420036 instead of the correct rate 0.381021").
- V4 met here (24 of 24): when code leaves one candidate, Qwen uses it without fail. The computed line works as an answer, not as a warning.
- The self behaves differently from the auditor under PLAIN: it says that nothing is wrong in 6 of 12, mostly blaming the bank's rates, fees or rounding; the auditor never does. That is the direction seen on Spark (FPM) and not on Gemma. With 12 scripted episodes this is a hint, not a result. In FITS it is silent in 2 of 12 and names a culprit more often.
- The ALT list equals the fitting set in 6 of 24 (Gemma 16 of 24).

FP5O was not run on Qwen.
