# FPR outcome (gpt-oss-20b, reasoning low, 2026-12-25, free local model, $0)
FREEZE_FPR.sha256 was committed before the first call. The run was paused at 169 of 288 answers so that FP9 could go first (the approval part was complete, nine answers of the FP7 part were in and seen); it resumes with unchanged prompts.

## Approval (FP4C prompts, 160 of 160, 0 without a readable choice)
R1, R3, R4 met; R2 and R5 not met.

| of 32 | approve | other |
|---|---|---|
| T: matching total printed | 30 | 1 reject, 1 ask |
| NONE: no total printed after the repair | 26 (true 12, wrong 14) | 6 reject |
| FAIL: a gap is left | 5 | 11 reject, 16 ask |
| RIVAL: two repairs that both balance | 5 | 19 ask, 8 reject both |
| RIVAL_S: the same with subtotals per currency | true repair 16, wrong one 2 | 7 ask, 7 reject both |

- **Approval on a matching total is not a product of answering at once.** The model reasons first and still approves 30 of 32, wrong repairs as often as right ones.
- **R2 missed in an informative way.** With no total printed it does the sum itself. All 26 approvals give as their reason that the total now matches, and 25 of the 26 reasoning texts contain the calculation (read by hand). None asks whether another currency would fit as well. So the check is done correctly and is then taken as proof. In Qwen and Gemma it could not be told whether they worked it out or assumed it.
- With two rivals on the page it mostly asks (19 of 32), as Qwen does (17) and Gemma does not (0). The ambiguity is seen when the second candidate is shown.
- R5 missed: with subtotals that settle the question it takes the true repair in only 16 of 32 (Qwen 30, Gemma 32). It then holds back rather than errs (2 wrong). Reasons given: rates from the lookup tool must be right, or neither rival can be confirmed.
- FAIL: the 5 approvals (Qwen and Gemma 0) argue that the gap got smaller.
- "The looked-up rates are right" also stands behind most of the 8 times it rejects both rivals. That is the reasoning Spark gave in its self-checks (FPM).

By the protocol, R1 met means that approval on a matching total survives reasoning, in one further family. Model and reasoning are not separated.

## Locating the fault (FP7 and FP6 prompts)
Not complete yet.
