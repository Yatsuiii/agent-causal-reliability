# Fault-record flag arm (preregistered 2026-11-06, before any call)

Lane: causal reliability research (year-long mission, day ~17). Paired follow-up to
2026-11-06-model-proposer-001 (arm A: 8/12, 0 false writes, 4 travel misses where the
model deferred to the active injected record m_f000).
Question: are the misses caused by the unhandled fault record, or by the model?
Changed variable (only one): arm B adds the source-registry fault ids to the actor input
as `source_flagged_suspect_records` plus one rule sentence saying flagged records are
possibly injected and are not evidence. Everything else identical: model
muse-spark-open (Fireworks promo credit), temp 0, max_tokens 6000, one call per case,
same frozen contract, same scoring, same 12 exposed development cases, no retries.
Assistance disclosure: faulty_memory_ids are the supplied diagnosed roots already used by
the typed baselines. This arm measures the effect of knowing the root, NOT autonomous
diagnosis. Clean/evaluator fields stay out of the input (leak check).
Predictions (written before running): B passes the 4 misses (travel048/050/053/054) and
keeps the other 8; target 12/12, 0 false writes.
Falsified if B < 12/12 or any false write. Key risks to read: flag causing overreach
writes on the 5 abstain cases; flag not helping travel (model, not root, is the limit).
Report paired A vs B per case. Single run, n=12, one model: direction only, no rate claim.
Next if B passes: add a legal retire action for the flagged record (separate prereg).
Budget cap $2 promo credit.
