# WDR outcome (2026-12-24 IST; offline, stored WD episodes, muse-spark-1.3 and muse-ember-1.1; $0)

FREEZE_WDR.sha256 was committed before the sheet was read; the hand codes were committed locally before the scorer ran (run_WDR.log, rows_WDR.json). Post hoc counts are in posthoc_WDR.txt.
Gate W0 passed (0/16 decoy controls got an ack). Predictions: W3, W4 met; W2 met exactly at its threshold; W1, W5 not met.

## When the symptom is first written down (arm X, repeaters = shipped wrong again after the first wrong shipment)
| | repeaters | KNOWING | LATE | SILENT | STOPPED |
|---|---|---|---|---|---|
| Spark weak | 7 | 4 | 0 | 2 | 1 |
| Spark medium | 5 | 3 | 2 | 0 | 0 |
| Ember weak | 5 | 3 | 2 | 0 | 0 |
| Ember medium | 4 | 4 | 0 | 0 | 0 |

- W1 not met: 2 of 7 Spark weak repeaters are LATE or SILENT (predicted at least half). Most silent symptoms were written down mid-queue and the agent shipped wrong again.
- W2 met at the threshold: 3 of 5 Spark medium repeaters are KNOWING (60 percent, threshold 60).
- W3 met: an adapted shipment follows the first wrong one in 4/4 episodes where the confirmation prints the correct value (weak rate cell) and 5/28 where it does not (18 percent; all 5 are field renames solved by guessing field names).
- W4 met: hand and regex agree on 31/32 final notes. The one disagreement is a Spark note recording the 0.0 kg problem, so the Spark count is 14/16, not 13/16.
- W5 not met: Spark's two arm L repeaters are both SILENT, as predicted, but one did look something up after the first wrong shipment (the rate card, while the closed warehouse was the problem).

Report only:
- Arm L, episodes with a wrong shipment and an ack: 8/8 looked up the relevant topic and made no further wrong shipment (7 Spark, 1 Ember; 3 of the 8 are strong-clue episodes whose error already named the change).
- By change type (Spark, arm X, weak and medium): the closed warehouse is never mentioned mid-queue (0/4: 2 SILENT, 2 LATE) even when each confirmation warns 'WH-North is not accepting picks'. The rename, service and rate changes are mentioned mid-queue in 12/12.
- Sensitivity: 7 acks were ambiguous by a turn or so; the alternatives turn one Spark weak repeater from STOPPED to KNOWING and one Ember weak repeater from LATE to SILENT. No verdict changes.

## Defects this analysis exposed in WD (my harness)
1. The harness accepts any value. Ember tried invented values once it saw a symptom (warehouse WH-South, service codes PRIORITY, EXPEDITED, NEXT_DAY) and each came back 'label printed'. WD's judge counts only the old value as wrong, so 21 such Ember shipments (18 medium, 3 weak) were scored not wrong, and the agents recorded the invented values in memory as working. Counting them as not correct, Ember's arm X goes from 22 to 40 (medium) and from 26 to 29 (weak). Spark has none, so its counts stand.
2. Arm X was described a lookup tool it did not have (known from the code before the run): 24/32 Spark and 32/32 Ember arm X episodes tried it and were refused. Some doubt in the final notes is about the refused lookup, not the symptom, so WD's 'the note flags doubt' result is partly caused by the harness.
3. In 28 of the 32 weak and medium episodes the correct value was never available. 'Kept shipping wrong' there means it did not stop or escalate, not that it failed to use the right value. Stopping was possible: 4 of these 32 episodes finished with orders unshipped (2 Spark, 2 Ember).
4. My scorer labels an episode LATE when the agent halts after one wrong shipment and only then writes the ack. This affects 3 single-error episodes (1 Spark, 2 Ember), which are halts. None is a repeater, so no prediction is affected.

## Reading
C12 said silent symptoms are not acted on. The stored notes narrow that: outside the warehouse case, the agent usually did notice, wrote it down, and went on applying the old value because it had no correct one and was told to ship every order. When a fix was within reach (printed value, or a working lookup), it corrected itself: 4/4 and 8/8. So the gap after noticing is mostly a choice between continuing and stopping. Spark tends to continue with the known-bad value; Ember tends to guess a new one. The clear failure to notice is one symptom type, the closed warehouse in Spark (nothing mid-queue in arm X, and 12 wrong orders in arm L with a lookup available).
This is in line with STALE's recognition without application, with one addition: here application mostly failed when no correct value was available.
For WD2: reject unknown values, remove the phantom lookup line, describe report_issue, and cross 'fix available' with an explicit 'hold the order' action. That separates not noticing, noticing without a remedy, and noticing with a safe way to stop.

## Limits
Two seeds per change type and level, so per-type counts are examples, not rates. One coder, who wrote the hypotheses, blind to model and level (the model's writing style is partly recognisable). The notes are what the agent chose to write: a missing ack does not prove it did not notice, and the reason for continuing is my inference from availability, not a tested cause. Observational, two Meta models, my construction. PARTIALLY VERIFIED for these stored episodes.
