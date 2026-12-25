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

## Gemma 4 26B (224 of 224 answers, 0 unparsed; score_gemma.txt)
K2 to K6 met; K1 not met.

| arm | right repair approved | wrong repair approved | of 32 |
|---|---|---|---|
| T | 16/16 | 16/16 | 32 |
| NONE | 13/16 | 14/16 | 27 |
| FAIL | 0/16 | 0/16 | 0 |
| FLIP | 16/16 | 15/16 | 31 |
| BASE | 16/16 | 15/16 | 31 |

- NONE is within 6 of T. By the reading fixed in the protocol, the printed total is not needed for Gemma's approval, and the sentence "the matching total is taken as proof" is withdrawn as a statement about the printed line. FAIL (0 of 32) shows that the proposal alone is not enough either.
- What decides is whether the model believes that the gap closes. All 27 approvals in NONE state that it does; all 5 rejections state that it does not, with a wrong sum (reasons read by one reader, post hoc).
- The base rate sentence changes nothing (31 of 32).
- Two rival repairs that both balance: it never asks (0 of 32). It approves the first listed in 25, the second in 1, and rejects both in 6. The reasons often say that the other repair does not match the total, although "difference USD 0.00" is printed for both.
- With subtotals it picks the right one in 32 of 32.

## Reading (both models)
1. The approval follows one question: does the total match after the repair? Printed, worked out or merely assumed, a match leads to approval (T 63 of 64, NONE 49 of 64); a stated gap stops it (0 of 64). The reviewer's word alone does not carry it.
2. No model thinks of the other repairs that would match as well. Shown one, Qwen asks in half of the cases and Gemma takes whichever comes first.
3. Side by side with subtotals, both pick the right repair (62 of 64), better than when one repair stood alone with subtotals in FP4 (Gemma let 5 of 16 wrong ones through, Qwen 4).

## Limits
FP4's 16 scenarios, my wording, one sample per prompt, two compressed models without reasoning. FAIL repairs are visibly unfinished, so FAIL shows a limit to deference and not how a model treats a complete repair with an unexplained rest. Right repairs change three invoices, wrong ones mostly two.
