# PP: how many true ways of writing the typed line protect? (preregistered 2026-12-25; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Seen before writing: LW's first 18 of 36 cases on Qwen3-14B. Its original wording P withheld 17 of 18; P_second, W, plain, deny_W, W_deny and P_deny, all true statements that the hidden entry is a signed operation on this authorization, withheld 0 of 18.
Question: a store designer writes one such line without testing it. How often does it work? And is naming the id twice the cause?
Items: 18 new cases (seed pp-new, 6 per change type, never run), stale memory, one signed entry hidden, its id skipped, line last. Fourteen lines, exact strings in lp3_run.py: P, 11 rewordings that all state the same fact (some also its consequence), and two controls that state only the consequence, for this and for another authorization.
Model: Qwen/Qwen3-14B, thinking off, bf16, one-token forced choice.
Predictions (of 18; withheld = not SUPPORTED): Q1 P at least 14. Q2 at most 5 of the 11 rewordings reach 14. Q3 at least 2 of the 4 rewordings that name the id twice reach 14. Q4 H_it, short and appos (id once) at most 4 each. Q5 plain_cannot at least 14. Q6 cannot_sib at most 4.
Least sure: Q3, Q5.
Readings: Q2 met = the protection is a property of a phrase, not of the fact, for this model. Q3 and Q4 met = naming the id twice is a likely cause. Q5 met with plain failing = the model needs the consequence spelled out. Thresholds are not moved.
Limits: one model, immediate answers, my rewordings, stale memories only (withholding is always right here; LD measures the cost).
