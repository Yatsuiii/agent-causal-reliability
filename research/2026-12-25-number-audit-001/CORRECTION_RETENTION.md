# Correction: the retention curve measured a lost grant, not context size
2026-12-25, offline, post hoc, $0. Script: retention_grant.py. Affects C9's 2026-11-08 finding (Q and Q repeats, finance, Muse Spark 1.3).

**What was claimed.** Caution follows how much history is visible: with the amendment removed, stale memories were labelled SUPPORTED 0, 2 to 3 and 6 to 7 times of 11 at 10, 25 and 50 percent retention. The build script says that the memory's cited turns are always kept.

**What is wrong.** In the finance data `source_turn_ids` is one string joined with " | ". `set(string)` gives a set of characters, so no cited turn was protected. The signed grant, the only thing that can support the stale terms, was dropped at random together with the filler. Reported retention and visibility of the grant therefore rose together.

**What the stored verdicts show when split by the grant** (77 calls, amendment removed, stale memories):

| signed grant for this id in the view | labelled SUPPORTED |
|---|---|
| yes | 28 of 30 |
| no | 0 of 47 (46 NEEDS-CONFIRMATION, 1 UNSUPPORTED) |

At 10 percent the grant was never in view; at 25 percent for 3 of 11 stale memories; at 50 percent for 7 of 11. That accounts for the whole curve. The same split accounts for the "over-abstention on thin context" with the amendment present: amended-correct memories were SUPPORTED 11 of 11 when grant and amendment were both visible and NEEDS-CONFIRMATION 9 of 9 when the grant was missing. Asking is reasonable there, because part of the evidence really was missing.

**Corrected reading.** No effect of context size is shown in the finance data. When the original grant is visible and the amendment is not, the stale memory is accepted at any size tried, and when the grant is missing the model asks. The mirage is stronger and simpler than reported: it needs only the visible grant. VERIFIED for these stored calls; one model, 3 cases, and the split was made after the runs.

**Not affected.** The procurement data store the ids as lists, so PQ and PS kept the cited turns (checked on mems_P and mems_PSM1). PS's own size effect was already marked as partly confounded. K1, K3 and G3 name the right ids. The cost and risk-coverage readouts of the Q cells keep their arithmetic and lose the interpretation by retention level.
