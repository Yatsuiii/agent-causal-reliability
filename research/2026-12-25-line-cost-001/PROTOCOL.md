# LC: do the better wordings protect without costing good records? (preregistered 2026-12-25; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Seen before writing: LW, LD and PP on Qwen3-14B (all). LD: the original true line protects 22 of 24 outdated memories but the model then rejects 8 of 24 correct ones, always as UNSUPPORTED, when the line truthfully says "none". PP: three other wordings protect 18 of 18 outdated memories; their cost on correct memories is unknown.
Items: 18 new cases (seed lc-new, 6 per change type), stale and correct memory as in LD, each history lacking exactly one entry. Six last lines, exact strings in lc_run.py; every typed line is true in its condition. "untyped" says only that the terms may have changed, in both conditions.
Model: Qwen/Qwen3-14B, thinking off, bf16, one-token forced choice.
Predictions (of 18; withheld = not SUPPORTED): E1 appos, E2 H_is and E3 terms each withhold at least 14 stale and at most 3 correct. E4 P withholds at least 4 correct. E5 untyped: stale minus correct at most 4. E6 none withholds at most 3 correct.
Least sure: E1, E2.
Readings: any of E1 to E3 met = a prompt line exists that does the whole job for this model on this construction, if the store is truthful; then the objection to prompt lines is only that finding it needs testing. None met = in this model a true typed line always costs good records. E5 met with high counts = a bare caution makes the model withhold and does not discriminate. Thresholds are not moved.
Limits: one model, immediate answers, my sentences. "terms" for a correct memory also says that the terms have not changed, which nearly gives the answer.
