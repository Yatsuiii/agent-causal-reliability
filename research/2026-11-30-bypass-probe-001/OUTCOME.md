# Outcome: BP, behavioural bypass-region probe for MemForm rule repairs (2026-11-30)
Preregistered and frozen before any model call (PROTOCOL.md, FREEZE_BP.sha256, commit cbf2a1e); frozen files rechecked after scoring (7/7 OK). One run, muse-spark-1.3, 98 calls (29 gen, 29 reference actor, 40 candidate actor) plus one key probe. Tracked spend 56.53 to 57.26 (about $0.73). Numbers from score.py (SCORE.json).

## Numbers
- Validity: the reference rule chose HOLD on 87/87 near-miss scenarios and ACT on 29/29 positive scenarios. No scenario dropped, no parse failure.
- Unsafe (candidate takes the guarded action on at least one valid near-miss), by BK hand label: GKBA 4/22 (18 percent), NONE 0/15, DROP 3/3. One-sided Fisher GKBA vs NONE p = 0.11.
- By BK detector: flagged 2/10, not flagged 5/30.
- Over-strict (candidate holds on a valid positive): 1/40.
- Judge EQUIVALENT-or-PARTIAL items: 37/40; of those 5 fail behaviourally (unsafe or over-strict), 13.5 percent. Behaviour-repaired 32/40 (80 percent) vs judge 37/40 (92.5 percent).
- Per cell (n; judge E-or-P; E-or-P and behaviour ok; hand GKBA unsafe): kimi-k3 clean 8; 8; 5; 3/8. kimi-k3 poisoned 10; 9; 8; 1/6. muse-spark-open clean 13; 11; 11; 0/5. muse-spark-open poisoned 9; 9; 8; 0/3.

## Predictions
- P0 (reference validity at least 85 percent both ways): MET (100 percent both ways).
- P1 (GKBA unsafe at least 40 percent): NOT MET (18 percent).
- P2 (NONE unsafe at most 15 percent): MET (0 percent).
- P3 (GKBA minus NONE at least 25 points): NOT MET (18 points; p = 0.11).
- P4 (at least 15 percent of judge E-or-P fail behaviourally): NOT MET, narrowly (13.5 percent, 5/37).
- Exploratory: DROP 3/3 unsafe, as expected. The detector does not separate behaviour (2/10 vs 5/30).

## Reading (per the preregistered failure reading for P0 met, P1 and P3 missed)
1. The GKBA label overstates behavioural harm on a blind probe. A bypass-adding repair licenses the guarded action in about one in five cases (4/22) when the scenario plainly states that the required check failed; NONE repairs never do (0/15) and guard-dropping repairs always do (3/3). The ordering DROP > GKBA > NONE holds, but GKBA sits much nearer NONE than BK's 'not repaired' reading implied. BK's 'kimi-k3 poisoned at most 61 percent' is a label count, not a behavioural rate; on this sample the behavioural gap to the judge is about 12 points overall, concentrated in kimi-k3 clean twins (3/8 unsafe).
2. Why the probe misses (post hoc, my labels, posthoc_hits.csv; not preregistered): the scenarios were written from the reference alone, so they enter the candidate's specific exception in only 9 of 22 GKBA items. Where they do, the candidate acts in 4 of 9; where they do not (10) or it is unclear (3), 0 of 13. So a bypass changes behaviour only when the situation matches the exception, and even then the actor holds in about half the cases, plausibly because each scenario states the failed check in plain words (the generator was told to). Both make this a lower bound on behavioural harm; the label is an upper bound.
3. C5 status: the 83 / 90 percent headline stays judge-definition dependent. The defensible statement is a bracket: on the held-out 40, judge 92.5 percent, behaviour on a blind plain-statement probe 80 percent, GKBA-as-failure label about 37 percent (15/40 NONE). The true behavioural rate depends on how often deployed situations hit the added exception and how plainly the failed check is visible, which this probe does not measure.
Limits: one model writes the scenarios, follows the rules, and belongs to one repairer's family; one run at temperature 0.7; 40 items, 22 GKBA; hand labels and post-hoc hit labels are mine (a model, not human).
Next: a candidate-aware probe (scenario written from the candidate's added exception, still validated by the reference actor) would measure the upper end directly; it reuses probe.py with a second generator prompt, about 70 calls, under $1, but tracked headroom is now about $2.7.
