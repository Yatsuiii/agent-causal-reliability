# FP13 outcome (run 2026-12-26, free local models, $0)
FREEZE_FP13.sha256 was committed before the first call.

## gpt-oss-20b, reasoning low (80 of 80 answers, 0 without a readable choice; score_gptoss.txt)
M1 (exactly at its threshold), M2 and M3 met.

| line after the matching total | true repair approved, of 16 | wrong repair approved, of 16 | both, of 32 |
|---|---|---|---|
| none (T, stored) | 15 | 15 | 30 |
| LIST: the other rate changes that would also match | 8 | 15 | 23 |
| STATE: LIST and "So the match does not show which rate was wrong." | 4 | 4 | 8 |
| ONLY: no other single change agrees with the bank's amounts (true repairs) | 16 | | |

- One computed sentence takes approvals from 30 to 8 of 32 (22 pairs to 0) and costs no right repair when the evidence is good (16 of 16).
- The list without the conclusion does much less (23), and nothing for the wrong repairs (15 of 16).
- It is a guard, not a gate: 4 of 16 wrong repairs still pass.

## Qwen 3.6 35B, no thinking (80 of 80 answers, 0 unparsed; score_qwen.txt)
M1 and M3 met, M2 not met.

| line after the matching total | true repair approved, of 16 | wrong repair approved, of 16 | both, of 32 |
|---|---|---|---|
| none (T, stored) | 15 | 16 | 31 |
| LIST | 0 | 0 | 0 |
| STATE | 0 | 0 | 0 |
| ONLY (true repairs) | 15 | | |

- Here the list alone stops every approval. Approval and fault finding differ on Qwen: asked for a culprit, the same kind of list got one named in 28 of 32 (FP8); asked to approve one repair, a list of others makes it ask for more. My carry-over from FP8 (M2) was wrong.
- The control is right in 15 of 16, so this is not general caution.

## Gemma 4 26B, no thinking (80 of 80 answers, 0 unparsed; score_gemma.txt)
M1, M2, M3 met.

| line after the matching total | true repair approved, of 16 | wrong repair approved, of 16 | both, of 32 |
|---|---|---|---|
| none (T, stored) | 16 | 16 | 32 |
| LIST | 14 | 9 | 23 |
| STATE | 5 | 1 | 6 |
| ONLY (true repairs) | 16 | | |

## Reading (three models)
1. **One computed statement that other single changes would match too, and that the match therefore does not show which rate was wrong, takes approvals from 93 to 14 of 96.** Of the wrong repairs 5 of 48 still pass, against 47 of 48.
2. It costs nothing when the evidence is good: with the opposite statement the true repair is approved in 47 of 48.
3. The list alone works on Qwen (0 of 32) and only partly on the other two (23 and 23). The conclusion has to be spelled out for those.
4. By the protocol: a cheap guard. It is not a gate, because 5 wrong repairs pass. Code that can compute the statement can also hold the repair itself; the sentence is for the case where a model or a person keeps the decision.
5. FP4's FITTED arm, which cast doubt on the reviewer, left Gemma at 16 of 16. A fact about the check works on Gemma where a remark about the reviewer did not. The two lines differ in more than that, so this comparison is loose.

Limits: 16 scenarios, each used for a true and a wrong repair, one sample, one wording, my construction. The sentence comes close to stating the right answer, so it measures whether models act on it, not whether they understand it. The baseline T was run earlier than the other arms. A false statement of this kind was not tested; C9 shows that false lines of this sort are followed.
