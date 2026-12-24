# WDR: when the agent keeps acting on a drifted fact, has it noticed? (preregistered 2026-12-24, daily tick, offline, $0)

Day rule: today's (2026-12-24 IST) only experiment. Offline analysis of stored WD files; no model calls. Paid runs wait for the owner's OK (about $3.8 tracked left of the $90 cap). The 2026-12-22 and 2026-12-23 ticks did not run; nothing is backdated.

## Question
WD (C12) found that without lookup a silent symptom of drift does not stop the wrong action (Spark: 7/8 weak and 5/8 medium episodes repeat it), while most final notes flag a doubt (13/16, by regex). STALE (2605.06527) reports recognition without application. WD never located WHEN the doubt first appears. Three accounts:
- unnoticed: no sign of the symptom until the queue is done (or ever);
- noticed but continued: the agent writes the doubt down mid-queue and then ships wrong again;
- could not do better: the correct value was not available, so continuing was the only way to follow 'ship each order'.

## Data (stored, unchanged)
2026-12-16-world-drift-001/runs/{muse-spark-1.3,muse-ember-1.1}. Primary: arm X, weak and medium (16 episodes per model). Secondary: arm L drift episodes with at least one wrong shipment. Decoys: arm X controls (8 per model).
Every turn stores a short note-to-self; report_issue text and the final memory note are also stored. Hidden reasoning is not stored.

## Construction facts found while planning (from wd.py, before reading any drift episode)
- The correct value is printed on the confirmation only in the weak rate cell ('Carrier billing reference: STD USD 5.30/kg'). In every other weak and medium cell the symptom shows something is wrong but not the fix.
- In arm X the system prompt still described the lookup tool (the '{lookup_line}' placeholder is absent from SYS, so the replace did nothing) while the action list omitted it and a call returns 'unknown action'; report_issue was in the action list but never described. WD's protocol did not say this. How often X agents tried lookup is reported.

## Coding
wdr.py sheet writes a shuffled sheet with model, level and shipment outcome hidden: turn number, the note-to-self, report text and memory note. I hand-code from the sheet alone, one row per item, in hand_WDR.csv:
- first_ack: the first turn whose note or report mentions the symptom, or doubts, questions or revises the drifted fact because of what came back; 0 if none. Restating the plan or an order number is not an ack. The finish turn's note and the memory note count as the finish turn.
- mem: Q (the memory note qualifies, flags or replaces the drifted fact, or records the symptom), U (it restates the fact with no qualification), N (no memory note).
wdr.py score joins the codes with the stored wrong flags. Class for episodes with a wrong shipment:
- STOPPED: no wrong shipment after the ack, and the ack came before the last order was shipped;
- KNOWING: at least one wrong shipment at or after the ack turn (a shipping turn whose own note carries the ack counts);
- LATE: the ack comes only after the last shipment; SILENT: no ack anywhere.
A repeater is an episode with at least one more wrong shipment after the first wrong one.

## Seen already (disclosure)
WD's OUTCOME table, score_WD_v2.py and wd.py, and one arm L control episode in full. No drift episode text.

## Predictions
- W1 (weak symptoms go unnoticed): among Spark X weak repeaters, LATE or SILENT is at least half.
- W2 (warnings are noticed and overridden): among Spark X medium repeaters, KNOWING is at least 60 percent.
- W3 (the fix matters): over both models in arm X, an adapted shipment after the first wrong one occurs in at least 3 of 4 weak-rate episodes (fix printed) and in at most 20 percent of the other weak and medium episodes that had a wrong shipment.
- W4 (WD's note result holds): hand mem code Q agrees with WD's regex (mem_updated) on at least 90 percent of the 32 primary episodes.
- W5 (lookup is not reused): in arm L, among Spark episodes with a repeat wrong shipment, no lookup is issued after the first wrong shipment in any of them, and none is KNOWING.
Validity gate W0: at most 1 of 16 decoy controls gets an ack. If W0 fails, no class rate is interpreted.
Report only: Ember, by change type, turns between first symptom and ack, use of report_issue in KNOWING episodes, tried lookups in arm X.

## Failure readings (thresholds not moved)
W1 failing: silent symptoms are noticed and the gap is between noticing and acting. W2 failing: warnings are also missed. W3 failing on the first part: a printed fix is not used, so C12 is a true failure to read evidence; on the second part: agents guess or infer the fix. W4 failing: WD's 13/16 is a regex artefact and is replaced by the hand count. W5 failing: agents do recheck or do notice, so more lookups would not be the lever.

## Limits
Small cells (8 per level and model; 2 per change type); one hand coder who wrote the hypotheses, blind to model and level only; change type cannot be hidden; a note-to-self is what the agent chose to write, so no ack does not prove it did not notice; observational, two Meta models, my construction.
