# RG: what do the proposed corrections do to the ledger, and can code tell the good ones apart? (offline, preregistered 2026-12-25 IST, $0)
Stored data only: the FP2 and MT diagnoses of muse-spark-1.3 (fault episodes, all cells). It uses no model call, so it runs beside FP3, which is the day's experiment.

Seen before writing this: every exact-set and flag count of FP2, MT and FPM, and one episode's corrections (fp2F0_early). Not seen: what the corrections add up to, or what happens to the ledger when they are applied.

Why: FP has scored whether a diagnosis names the right invoices. A user cares about the ledger after the corrections are applied. A total that the bank supplies also gives code a test that needs no model: accept a set of corrections only if the corrected ledger adds up to the bank's total.

Definitions. A proposal is a diagnosis with anything_wrong true and at least one usable numeric correction for a listed invoice. Applying it replaces those posts. Error = sum over invoices of |post minus true|. HEALED: every invoice within FP2's tolerance (max of 0.02 and 0.5 percent) afterwards. BETTER, WORSE: error falls or rises by more than 0.05 without healing. Gate T: |corrected total minus bank total| at most 0.05. Gate C (CUR cells only): the same for every currency's subtotal.

Predictions (AGG = total-only cells at low effort, self and auditor, sets R and F pooled):
- G1: applied without a gate, at most 15 percent of AGG proposals leave the ledger WORSE.
- G2: gate T accepts at least 90 percent of HEALED proposals in AGG.
- G3: gate T rejects at least half of the AGG proposals that do not heal.
- G4: at least 90 percent of the AGG proposals that gate T accepts are HEALED, but at least one is not (a wrong currency can be made to add up).
- G5: in CUR cells gate C accepts no proposal that does not heal.
Report only: the same per set and role, high effort, USD error left before and after, and a code-only repair of CUR (rate = bank subtotal / amounts), which needs no model at all.
Failure reading: G1 failing means acting on a diagnosis is itself a risk. G2 failing means rounding or a missing correction breaks an otherwise right repair. G3 or G4 failing in the direction of many wrong accepts means a matching total is weak evidence, and the check needs subtotals. Thresholds are not moved.
