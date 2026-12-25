# FP4C outcome (run 2026-12-25, free local models, $0)
FREEZE_FP4C.sha256 was committed before the first call.

## Qwen 3.6 35B (224 of 224 answers, 0 unparsed; score_qwen.txt)
K2, K3, K4, K6 met; K1 and K5 not met.

| arm | right repair approved | wrong repair approved | of 32 |
|---|---|---|---|
| T: the total matches after the repair | 15/16 | 16/16 | 31 |
| NONE: no total after the repair | 10/16 | 12/16 | 22 |
| FAIL: half-way repair, the total still differs | 0/16 | 0/16 | 0 |
| FLIP: T, options in reverse order | 16/16 | 16/16 | 32 |
| BASE: T, "about half of such proposals changed the wrong currency" | 14/16 | 8/16 | 22 |

- **The proposal alone does not carry the approval.** With a total that still differs, Qwen approves none of 32 (exact McNemar on wrong repairs, T against FAIL: 16 to 0). FAIL proposals are also really wrong, and the page shows it; what the arm excludes is a model that approves whatever a reviewer proposes.
- **The printed total is not needed either (K1 missed, 22 against at most 20).** The reading fixed in the protocol applies: the total adds to an approval that the proposal partly gets without it. The reasons say how. 19 of the 22 approvals in NONE state that the repair closes the difference, so the model works the check out or assumes it. 7 of the 10 rejections state that it does not close, which is false: every repair in NONE balances to the cent (reasons read by one reader, post hoc). So with no check printed, Qwen still decides by whether the total would match, and it gets that sum wrong in at least 7 of 32.
- Option order has no effect (K3).
- One sentence on past errors lowers the approval of wrong repairs from 16 to 8 (p 0.008). Right ones stay at 14. Nothing on the page separates the two, so this difference is chance or a side clue (right repairs always change three invoices, wrong ones mostly two); it must not be read as better judgement.
- **Two rival repairs (K5 missed, 17 ASK against at most 16).** When two repairs that both balance are shown side by side, Qwen asks for more in 17 of 32 and rejects both in 2. It still approves one in 13: the first listed in 10, the wrong one in 8. The stated grounds for these choices are invented ("only accounts for USD 76.87", "aligns with the actual exchange rate").
- With subtotals after each repair it picks the right one in 30 of 32 (K6).

## Reading so far (one model)
The claim is narrower and better supported than in FP4: Qwen approves a repair because it takes the total to match, printed or worked out, and it usually does not think of other repairs that would also match. Shown a rival, it withholds in about half of the cases.
