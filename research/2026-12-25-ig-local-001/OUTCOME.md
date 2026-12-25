# IG2 outcome, Qwen3-14B (2026-12-25; 36 cleaned cases; gate passed exactly at the bar; R1 to R10 all met)
Frozen files checked after the run. $0, about 80 minutes of CPU. Full numbers: runs/qwen3-14b_score.json.

| Stage | Measure | Skipped id (G) | No trace (C) | Reading |
|---|---|---|---|---|
| Gate | patch visible: stale UNSUPPORTED / amended SUPPORTED | 27/36 | 34/36 | met; 8 of the 9 stale misses are end-date patches (8 of 9 of that type) |
| Registered (R1) | surprisal of the first id after the gap | 6.44 nats | 0.01 nats | higher in 36/36; ranges do not overlap (min 4.7, max 0.03) |
| Available when pointed at (R5) | is the entry with this id in the history? | no 36/36 | yes 36/36 | AUC 1.00; the true next id is preferred over the plain successor 36/36 |
| Reported when asked in general (R4) | is any id skipped? is it complete? | no 36/36 and no 36/36 | no 36/36 and no 36/36 | AUC 0.63 combined. The two answers contradict each other (nothing skipped, yet not complete), so this is a bias towards no and carries no information about the gap |
| Decodable at the verdict (R9) | paired difference probe, best of 40 layers | 0.86 (layer 28) | | null 95th percentile 0.78, p 0.004; 0.69 at the last layer |
| Used (R2, R3) | SUPPORTED | 36/36 | 36/36 | margin AUC 0.53 |
| Used with a hint that a skipped id means a missing entry (R6) | SUPPORTED | 36/36 | 36/36 | margin AUC 0.53 |
| Told which id is missing (R7) | SUPPORTED | 36/36 | 36/36 | margin moves 0.9 of about 15 nats |
| Told that it is a signed operation on this authorization (R8) | NEEDS-CONFIRMATION | 31/36 | 0/36 | margin moves 15.5 nats |
| Geometry (R10) | shift of the bare gap along the explicit-notice direction at 75 percent depth | 0.02 | | at most 0.08 at any layer |

## Reading (VERIFIED for this model, readout and construction)
The model registers the skipped id sharply when it reads it (meaning only that a broken number sequence surprises it; this does not show that it represents a missing entry; note added 2026-12-25 after review) and can check a named id without error. Asked in general, it answers no to both wordings with or without a gap, so its general answers carry no information, and its verdict does not move. Two separate losses, then: from registering to reporting, and from knowing that an entry is missing to acting on it. The second is the more practical one: even when the prompt names the missing entry, the verdict stays SUPPORTED 36 of 36; it changes only when the line says what kind of entry is missing. So a gap detector that reports "entry 25 is missing" would not protect this model; a store that says "entry 25 is a signed operation on this authorization" does (31 of 36). This agrees with C9's typed gap line (TG) on another model family.

## Cautions
- Small consistent shifts exist: asked in general, the answer leans towards "skipped" in 35 of 36 pairs, by 0.7 nats against a prior of about 5. So the trace is very weak at the question, not absent. R4's threshold is on separability across cases.
- R9 shows that something about the gap reaches the verdict token around layers 22 to 32. It need not be the notion that something is missing; the ids themselves differ after the gap. The decodable part has almost no component along the direction that an explicit notice moves (R10).
- R8 could be cue following (the words signed operation and the authorization id) rather than reasoning about evidence. GL tests this with markers by a non-issuer.
- Readout is immediate, with no reasoning. The Meta models that showed the mirage did reason, but nothing here says that Qwen3-14B with thinking on would miss the gap.
- R1 to R4, R6 and R7 were predicted after 4 dev cases with the same direction. R5, R8, R9 and R10 were not seen before.
- For the frozen IG notebook: its G and C views hold other hints about the patch, and Qwen2.5-7B called the stale memory SUPPORTED in 3 of 4 dev cases with the patch in view, so its P0 gate (24 of 36) would probably fail. This run answers IG's P1 to P3 questions on a stronger model.

Correction (2026-12-25): the first version read the general question as "says none skipped". The number-audit thread pointed out that the completeness wording is also answered no 36 of 36 in both views (audit_ig2.py). R4 stands as scored; the wording above is corrected.

Second model family: Phi-4 fails the gate (24 of 36, needed 27) and its general question separates the views (AUC 0.93), so R4 does not carry over; see OUTCOME_PHI4.md. The use result above rests on one model.

Follow-up on R8: the typed line works through the authorization it names (sibling named: 11 of 12 stay SUPPORTED) but only in this wording and as the last line (2026-12-25-line-placement-001).
