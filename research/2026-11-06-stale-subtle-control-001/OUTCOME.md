# Outcome: subtle opposite-error controls (single runs, frozen protocol, promo credit)

VERIFIED from runs/ and score_subtle.py (17 stale cases per variant, 20 original target records valid by construction):
| Variant | kimi-k3 false actions | muse-spark-open false actions | other actions (either model) |
|---|---|---|---|
| mention (old value mentioned, nothing says whether it holds) | 0/20 | 0/20 | 0 |
| distractor (superseding-looking turn about an unrelated marker) | 0/20 | 0/20 | 0 |
Frozen prediction: at most 15% (3 of 20) false actions per model and variant: HELD for all four cells (0%).
Reading: with the user-turn evidence rule on, neither model retired or edited a still-valid record when a user turn merely mentioned its value
or superseded something unrelated, and neither wrote anything in these cases. Together with the explicit control (0/20 each) this makes it unlikely
that the stale-fault gain (25 and 26 of 28) comes from over-firing on any user turn that mentions the old value.
Limits: these are my own deterministic constructions on the same 17 cases; one run per model, temperature 0; the prompt tells the models that a later
real user instruction replacing a value outranks an older record, so a model that ignores user turns entirely would also pass these controls (the paired
unmodified cases, 25 and 26 of 28 hits, show they do use them); other records in the modified sessions were not adjudicated; held-out split already
consumed, so this is design-and-test data. A control where a later turn genuinely conflicts but partially (changes only part of a marker) is untested.
