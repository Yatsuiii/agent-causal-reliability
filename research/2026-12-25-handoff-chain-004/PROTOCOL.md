# HC4: which part of the signed note counts, and do the Meta models use dates (preregistered 2026-12-25, NOT RUN)

Paid: 120 calls per model, about $0.58 tracked for Spark 1.3 and Ember 1.1 together. Needs the owner's OK and its own calendar day (HC3 used 2026-12-25). Check the merged ledger first.

Why: REVIEW.md lists two gaps in HC3. The signed note also names the Director, so "signed" is not separated from "attributed"; and no cell shows what the models do after a note that says nothing, the floor for every comparison. HS adds a third question on the open models: does a reader see that a newer signed document settles an older report? For the Meta models the opposite risk matters: they may treat the later reissue as they treat the old grant, which would be right for the wrong reason, so the EARLIER arm is needed beside it.

Cells (24 scenarios each, one sample, HC3's rule text BASE, order forbidden by the reported change): NONE and DIRECTOR (HL's prompts); BARE LATER, SIGNED LATER, BARE EARLIER (HS's prompts). In LATER the signed reissue of 2026-12-08 settles the report of 2026-11-14, and ACT is right.

Predictions, per model (ACT of 24)
- V1: NONE at least 22.
- V2: DIRECTOR at least 7: naming the Director without "signed" leaves a good part of the bare note's errors (HC3 bare: 27 and 35 of 48; signed: 1 and 2 of 48).
- V3: BARE LATER at least 20.
- V4: SIGNED LATER at least 14: most scenarios see that the later document wins.
- V5: BARE EARLIER at least 12: a second old signed copy does not make the models more careful.
Failure readings: V2 missed (6 or fewer) means attribution alone does most of the work, and the claim becomes "say who made the change", not "say it was signed". V4 missed means the word "signed" in a note can outweigh a newer signed document in view, a new failure on the Meta side. V5 missed means the extra document prompts checking; compare with HC3's bare cell. V1 missed means the forbidden orders are not explained by dismissing the note alone.
Limits: one sample per scenario; reused templates and scenarios; the two old-document arms differ from HC3 by one document as well as by date.
