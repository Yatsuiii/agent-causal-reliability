# Held-out evaluation (preregistered 2026-11-06, before any held-out model call)

Lane: causal reliability / agent memory authority. Purpose: test whether what we saw on the 12
development cases holds on cases never used for any prompt, contract or scoring decision.
Held-out set: the 97 of 150 benchmark cases NOT in the exposed set (12 development cases, the 41-case
recorded-exposure cohort, and cases named in experiment or reading documents: 53 task ids, listed in
EXPOSED_EXCLUDED.json). Caveat: reading-010 ran deterministic offline structural analyses over all 150
cases (no model, no prompt tuning); I count that as non-exposure for this line but flag it. The split
was fixed by that rule, not sampled; no case was looked at beyond aggregate label counts.
Strata (case counts): customer_support stale 2, wrong_user 10; shopping poisoned 12, stale 9,
summary_drift 12, wrong_user 8; travel poisoned 12, stale 12, summary_drift 13, wrong_user 7.
Input to the model (actor): session turns, records (id, status, text only), tool-observation steps,
the affected-id list, with no typed assertions and no supplied root ids. Affected ids are the same
supplied-diagnosis assistance used on the development cases, disclosed. The prompt is the primed
development prompt generalized to span edits (no assertion list) with the `user` precedence sentence.
Native actions through the frozen update/delete operations with contract_v2 (evidence must resolve in
a retained, unaffected tool observation; edit `new` must equal the cited value; retire needs a claim
the cited value contradicts).
Truth: the benchmark authors' memory_ground_truth (source_faulty, derived_faulty, benign_active).
Targets T = labelled faulty records active in the snapshot (112 across 92 cases; 0 derived records are
active; 5 cases have no active faulty record and are over-action controls). Handled = edited or retired.
Metrics (per case and per stratum): hit = |handled ∩ T|; false_benign = |handled ∩ benign|; unlabeled
actions reported; clean case = all T handled and no benign touched (control cases: no action).
Baselines (computed, no model): null (hit 0, clean 5/97); supplied-roots script that retires the
registry's faulty ids (hit 112/112, 0 false, clean 97/97, uses assistance withheld from the model);
retire-all-affected (hit 59/112, false_benign 81, clean 24/97). The model is judged against these.
Models: muse-spark-open and kimi-k3 (Fireworks promo credit), temperature 0, max_tokens 16000, one call
per case, no retries of outputs, 6 workers.
Predictions (now, per model): overall hit rate at least 40% (hit/112), with the travel and shopping
wrong_user strata at least 70%; false_benign at most 10 over 97 cases; control cases acted at most 1 of 5;
clean cases at least 30 of 97 (beating retire-all-affected's 24). Unsupported strata (evidence only in
clean data) are expected to be mostly abstentions. Failing any is reported as is.
Not claimed: causal-agent efficacy, repeat stability (one run), human adjudication of edit content (edit
content is checked only against the cited tool value, not against a clean reference), or transfer
beyond this benchmark's templated faults. Budget: 194 calls of promo credit (cap $10).
