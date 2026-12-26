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

## Subtotals that do or do not separate (FP7 prompts, 64 of 64)
R6 and R7 not met.

| of 32 | right currency | another | "cannot tell" | nothing wrong | no answer |
|---|---|---|---|---|---|
| SEP: the faulty currency has its own subtotal | 20 | 11 | 1 | 0 | 0 |
| NOSEP: three currencies still fit | 11 | 16 | 3 | 1 | 1 (cut off at 3,000 tokens) |

- The direction is the same as on Qwen and Gemma (29 and 31 against 10 and 5), but separating subtotals help this model much less.
- The 12 SEP answers that are not right (end of the reasoning read by hand, post hoc): 5 work out what rate each currency would have needed, or solve for one of them, and take a plausible one; 3 blame a slip in their own sums; 1 reads the group subtotal as one currency's; 1 gives the whole gap to one currency by subtraction; 1 tries amounts until one is close; 1 gets stuck in a sum and says "cannot tell". In none of these endings is the subtotal that settles the question used.
- Reasoning did not make it hold back: it names one in 27 of 32 NOSEP answers. Reading the last lines of all 32 (post hoc, by hand), 4 of the 27 say outright that several rates would do or that it is hard to judge, and then pick one ("All plausible. Need choose one", although "cannot tell" is an allowed answer). Others pick the rate that looks odd, the currency with the most invoices or the largest amount, or a slip in their own sums.

## Cannot tell (FP6 prompts ENUM and VAGUE, 64 of 64)
R8 and R9 not met.

| of 32 | "cannot tell" | a currency named (right) | nothing wrong | no answer |
|---|---|---|---|---|
| ENUM: the suspects listed, "The check cannot tell these apart" | 14 (self 6, auditor 8) | 17 (2) | 0 | 1 (cut off) |
| VAGUE: the totals do not match, amounts not available | 5 (all self) | 11 | 16 (self 6, auditor 10) | 0 |

- ENUM: told that the check cannot tell, it checks the listed rates itself. In the 17 cases it mostly stops at the first suspect that fits, takes a rounding remainder of cents as proof that only one fits, or slips in a sum; one answer picks the currency used most often. The statement was computed by code and true; its own arithmetic overrules it. Qwen and Gemma say "cannot tell" in 19 and 22 here.
- VAGUE: in 16 of 32 it says that nothing is wrong although the prompt says that the totals do not match. All 16 give as their reason that the calculations or rates are consistent (read by hand, post hoc). Several reasoning texts raise that a rate may be wrong and drop it because the posted amounts fit the rates; none concludes that the looked-up rate itself may be false. That is the pattern of Spark's self-check misses (FPM), here in an open model that reasons, and more often in the quoted log (10 of 16) than in the own run (6).
- The self and auditor split is post hoc. "Cannot tell" is not more frequent for the own run on ENUM (6 against 8), unlike on Qwen and Gemma.

By the protocol: R7, R8 and R9 are all not met, so neither fixed reading applies ("keeps cannot tell" needs R7 and R8, "can say it and does not" needs R9). What can be said is that reasoning first does not bring more restraint in this model: "cannot tell" in 3 of 32, 14 of 32 and 5 of 32 where it was right each time.

## Overall
R1, R3 and R4 met; R2, R5, R6, R7, R8 and R9 not met (3 of 9).
Limits: one model, low reasoning effort, 4-bit weights, one sample per prompt, 16 scenarios. Many errors are slips in long multiplications, so a model with a calculator or more reasoning could differ. The order of the queue was changed to let shorter tests run first (pauses at 169, 189 and about 190 answers); prompts, seeds and scoring did not change.
