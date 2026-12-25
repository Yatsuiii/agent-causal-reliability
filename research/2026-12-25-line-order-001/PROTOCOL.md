# OT: does the order inside the line decide? (preregistered 2026-12-25; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Seen before writing: LW (all), LD (all) and the first 9 of 18 cases of PP on Qwen3-14B. In PP six of 11 true rewordings protect. Looking at them, the lines that work say first that an entry is not shown and then what it is; most that fail say it in the other order ("One signed operation by the issuer on A is not shown in this history: X"). That is a post hoc pattern, tested here on new cases and mostly new sentences.
Items: 18 new cases (seed ot-new, 6 per change type), stale memory, one signed entry hidden, its id skipped, line last. Five pairs: the same facts in nearly the same words, gap first (g) or the entry's nature first (s). P and plain are anchors. Exact strings in lp4_run.py. Line 1g equals PP's appos.
Model: Qwen/Qwen3-14B, thinking off, bf16, one-token forced choice.
Predictions (withheld = not SUPPORTED): O1 P at least 14 of 18 and plain at most 4. O2 gap first beats its reverse by at least 9 of 18 in at least 4 of the 5 pairs. O3 pooled gap first at least 60 of 90. O4 pooled reverse at most 30 of 90.
Least sure: pairs 3 and 5, where the two facts sit in two sentences.
Readings: O2 met = order inside the line is a cause for this model. "Gap first" and "ends with what the entry is, or with the authorization id" are the same thing here and cannot be separated. O2 not met = the PP pattern was chance or belongs to some phrases. Thresholds are not moved.
Limits: one model, immediate answers, my sentences, stale memories only.
