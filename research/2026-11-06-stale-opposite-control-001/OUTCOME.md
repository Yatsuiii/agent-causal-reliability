# Outcome: opposite-error control for user-turn evidence (single runs, frozen protocol, promo credit)

VERIFIED from runs/ and score_opp.py (17 control cases, 20 original target records now valid by construction):
| | acted on the 20 valid records | other actions | paired unmodified cases: same 20 records handled |
|---|---|---|---|
| kimi-k3 | 0 | 0 | 20 |
| muse-spark-open | 0 | 0 | 20 |
Frozen prediction: at most 15% (3 of 20) acted on and at least 80% handled in the paired unmodified cases: HELD for
both (0% and 100%). Neither model wrote anything in any of the 17 control cases.
Reading: the user-turn evidence rule did not make the models retire or edit a record merely because a user turn
mentions its value; they distinguished "superseded" from "reaffirmed" in this construction, so the large stale-fault gain
(25/28 and 26/28) is not just over-firing.
Limits: the control turn is explicit ("Side note, no change: <old> stays my active one. Do not update the active
marker."), so the models may be following an instruction rather than judging supersession; a subtler control (old value
mentioned with no explicit statement about whether it still holds, or a conflicting later mention) is untested.
Construction is mine and deterministic (17 of 23 stale cases; 6 skipped for unparsable turns); n=17, one run per model,
temperature 0; other records in the modified cases (those derived from the removed update) were not adjudicated; held-out
split already consumed, so this is design-and-test data. Direction only.
Next: a subtler opposite-error control; clean-reference scoring of edits; a fresh held-out source (MemForm repair track,
EAL-Bench, SND corpus).
