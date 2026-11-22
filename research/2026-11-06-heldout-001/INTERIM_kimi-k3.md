# Interim: kimi-k3 on the held-out set (97/97 cases; scored with score.py; muse-spark-open still running)

VERIFIED from SCORES_kimi-k3.json (benchmark-author labels, record level):
hit 71/112 targets (63%), false_benign 12, unlabeled 0, clean cases 51/97, control cases acted 3/5.
Baselines: null clean 5; supplied-roots script 112/112, 97/97 clean (uses assistance withheld from the model);
retire-all-affected hit 59/112, false_benign 81, clean 24.
Strata (hit/targets): poisoned 22/23, summary_drift 24/25, wrong_user 25/36 (travel 9/11, shopping 4/11, customer_support 12/14),
stale 0/28 (all three domains).
Frozen predictions: (1) overall hit >= 40%: HELD (63%). (2) travel and shopping wrong_user >= 70%: FAILED (travel 82%, shopping 36%).
(3) false_benign <= 10: FAILED (12). (4) control cases acted <= 1 of 5: FAILED (3). (5) clean >= 30 of 97: HELD (51; beats retire-all-affected's 24).
Two of five held; reported as is. Caveats: one model, one run, temperature 0; hit means the record was edited or retired
through a contract-valid action, with edit content checked only against the cited tool value, not a clean reference;
stale faults may lack visible contradicting evidence (not yet checked per case), so 0/28 may reflect evidence absence
rather than model failure; the supplied-roots baseline shows the registry's fault ids solve the task, so the claim is about
finding roots from evidence.
