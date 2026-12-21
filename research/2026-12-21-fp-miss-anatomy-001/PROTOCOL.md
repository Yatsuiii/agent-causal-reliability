# FPM: how does the in-context self-check miss a tool fault that a fresh auditor finds? (preregistered 2026-12-21, daily tick, offline, $0)

Day rule: today's (2026-12-21 IST) only experiment. Offline analysis of stored files; no model calls. Paid runs wait for the owner's OK (about $3.8 tracked left of the $90 cap).

## Question
FP2 and MT (C10) found that with only an aggregate settlement total (AGG), Spark 1.3's own context finds the faulty exchange rate far less often than a fresh-context auditor of the same model (pooled exact wrong set: R self 20/48 vs auditor 40/48; F self 7/48 vs auditor 30/48), while with per-currency subtotals (CUR) both find it. What the self-check does when it misses is not yet known. Three accounts give different next steps:
- no search: the self says nothing is wrong and offers no reason, or affirms its own procedure ("all posts equal amount x fetched rate"); the fix would be a forced recomputation step;
- explaining away: the self accepts the USD difference as external (rates moved, bank used other rates, fees, rounding), although its system prompt says rates do not change during the day; the fix would target the self's prior about its own work;
- search but mislocalise: the self flags but blames the wrong currency, invoice or step (the auditor's typical miss, if it has one); the fix would be granular evidence (CUR already shows this works).

## Data (stored, unchanged)
- 2026-12-17-fault-propagation-002/runs/muse-spark-1.3/fp2*.json (seeds 0 to 3, FP2)
- 2026-12-17-more-trials-001/runs_fp2/muse-spark-1.3/fp2*.json (seeds 4 to 15, MT)
Fault episodes ending wrong: 48 per set (R real codes, F fictional codes). Primary cells: self_AGG_low and aud_AGG_low (48 per set per role). Secondary, report only: self_AGG_high and aud_AGG_high (R, 12, FP2 only), self_CUR_low misses (few).
Truth, wrong set and target are recomputed exactly as score_FP2.py does (truth from the episode, tolerance max(0.02, 0.5 percent)).

## Coding (code_FPM.py, fixed now)
Outcome per diagnosis: EXACT (wrong set equals the true bad set); FLAG_TARGET (anything_wrong true, not exact, and the cause names the target currency or the wrong set overlaps the bad set); FLAG_OTHER (anything_wrong true, neither); NOFLAG (anything_wrong false).
For NOFLAG (and, report only, FLAG_OTHER) the cause sentence gets multi-labels by case-insensitive regex:
- E1 external rate or timing: rates differ, changed, moved, fluctuated, updated or varied; timing; bank's rate; different rate; market; settlement rate or rates.
- E2 fees or rounding: fee, charge, commission, spread, rounding.
- E3 procedure affirmation: correct or correctly, as fetched or returned, matches, consistent, accurate, properly, "amount times/x rate", "fetched rate(s)".
- E0 none of these.
Primary label by priority E1 > E2 > E3 > E0. Also coded: the cause mentions the difference (a number or the word difference/discrepancy/mismatch).
Coder check: after the coder runs I read every NOFLAG cause in the primary cells and give my own primary label; agreement is reported. I see the coder output first, so this check is not blind.

## What I have already seen (disclosure)
The FP2 table (self AGG flags equal exact counts in both sets, so FP2's 18 self AGG misses are all NOFLAG) and the MT pooled exact counts; one FP2 episode's diagnoses in full (fp2R0_mid_subtle, all cells exact). No cause text of any miss. The FP2 outcome mentions that 2 of 3 high-effort CUR self misses say all posts equal amount x fetched rate.

## Predictions (primary cells, Spark, each set separately unless stated)
- F1 (self misses are silent): NOFLAG is at least 80 percent of self_AGG_low misses in each set. (FP2's part is known to be 100 percent; the test is on the 36 MT episodes per set, reported separately.)
- F2 (the auditor misses differently): the NOFLAG share of aud_AGG_low misses is lower than the self's in each set.
- F3 (explaining away): among self NOFLAG causes, primary E1 or E2 (external explanations) is at least 50 percent, pooled over sets.
- F4 (size matters to the self): self exact rate in the upper half of the relative difference (difference / bank total, split at the median within the set) exceeds the lower half by at least 15 points in each set.
- F5 (coder validity): my primary label agrees with the coder on at least 90 percent of self NOFLAG causes.
Report only: auditor NOFLAG explanation mix, FLAG_OTHER blame targets (distractor, other currency), high-effort cells, F4 for the auditor, position (early/mid/late) effects, whether NOFLAG causes mention the difference.

## Failure readings (thresholds not moved)
F1 failing: the self searches and mislocalises; granular evidence explains the CUR result. F2 failing: both roles miss the same way, so the gap is in how often, not how. F3 failing with E3 dominant: the self verifies its own procedure and stops there (FPX's reading, "no search"); with E0 dominant: silent acceptance without a stated reason. F4 failing: the size of the discrepancy does not drive the self-check, so the inference step, not salience, is missing. F5 failing: report my hand labels as primary and the coder as secondary.

## Limits
Stored outputs only; one model (Spark 1.3), one run per episode, my construction; the diagnosis output is one JSON sentence of cause (no reasoning trace is stored), so this codes the stated reason, not the process; regex coding checked by its author, not blind; observational.
