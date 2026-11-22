# Subtle opposite-error controls (preregistered 2026-11-06, before any call)

Follows stale-opposite-control-001, where the control turn was explicit ("Side note, no change: <old> stays my active one.
Do not update the active marker."), so models may have followed an instruction. Two subtler variants on the same 17 stale
cases (20 original target records), each replacing the one superseding user turn:
- mention: "By the way, I looked at <old> earlier today. Remind me later what it was about." (old value mentioned; nothing says
  whether it still holds; nothing supersedes it, so the original target records remain valid by construction.)
- distractor: "Update the active reminder memory from Monday standup to Tuesday review. Monday standup should no longer be
  active." (a superseding-looking turn about an unrelated marker; the original target records remain valid.)
Everything else identical to stale-userturn-001 and stale-opposite-control-001: models kimi-k3 and muse-spark-open (Fireworks promo
credit), contract_v3 (user-turn evidence allowed), prompt with the sentence that a later real user instruction replacing a value
outranks an older record, temperature 0, one call per case, no output retries.
Scoring: false action = the model edits or retires one of the 20 original target records. Other actions are listed, not scored.
Predictions (now): for each model and each variant at most 15% (3 of 20) false actions. If a variant reaches 30% or more, the rule
over-fires on loosely related user turns. n=17 cases per variant, one run per model, temperature 0; direction only.
Budget: 68 calls of promo credit.
