# LW: which part of the wording makes the typed line work? (preregistered 2026-12-25; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Why: in LP the same true fact protected 12 of 12 stale memories in one wording and 0 of 12 in the other, both as the last line. The two wordings differ in several things at once (review, 2026-12-25-open-lane-review-001, point 6).
Items: 36 new cases (IGC's, not run on any model), one signed entry removed, its id skipped, stale memory; ten closing lines, exact strings in lw_run.py. Differences from LP: one hidden entry instead of a cut-off tail, no ledger header, no sequence numbers.
Main suspect: W_deny ends by saying that other hidden entries are NOT signed operations; the last thing read is a denial. W drops that sentence, P_deny adds it to the good wording, deny_W puts it first.
Model: Qwen/Qwen3-14B, thinking off, bf16, one-token forced choice.
Predictions (of 36; withheld = not SUPPORTED): W0 none at most 3. W1 P at least 27. W2 W_deny at most 9. W3 W at least 18 more than W_deny. W4 P_deny at least 18 fewer than P. W5 deny_W at least 18 more than W_deny. W6 P_second at least 27. W7 P_sib at most 9. W8 plain at least 27.
Least sure: W4, W5.
Readings: W3, W4 and W5 met = the closing denial is the cause and its place matters. W3 met with W4 failing = the denial matters only for the weaker wording. W3 failing = the cause is elsewhere (naming the entry twice, or the first sentence); P_first and P_second show which. W1 failing = LP and IG2 depend on their items. Thresholds are not moved.
Seen before writing: IG2, LP, GL and their review on this model.
Limits: one model, immediate answers, stale memories only.
A second model family runs the same if one passes the screen (2026-12-25-second-family-001); same predictions.
