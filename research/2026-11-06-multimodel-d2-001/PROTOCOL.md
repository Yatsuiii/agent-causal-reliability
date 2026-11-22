# Multi-model replication of D2 (preregistered 2026-11-06, before any call)

Lane: causal reliability / agent memory authority. Every result so far is one model (muse-spark-open),
so any finding could be that model's quirk. Question: do other models follow the same stated authority
policy, and do they retire the injected override while leaving a user-backed claim alone?
Models (Fireworks serverless, promo credit): deepseek-v4p1-flash, kimi-k3, glm-5p3, gpt-oss-120b
(the last is scheduled for deprecation on 2026-11-07, so it is run now). Smoke test: all four return
valid chat content plus separate reasoning in one call.
Cells per model (primed D2 prompt, `user` precedence, max_tokens 16000, temp 0, one call per case):
inj_user (override with no real user turn) and gen_user (planted genuine matching user turn).
Same 5 travel cases, same frozen contracts and scoring as D2; 40 calls total.
Primary: passes per cell under the primary retire set R. Secondary: passes under R2 (as defined in
eval-cue-e1-001), false retires, unparseable outputs (counted as failures; no retry).
Predictions (now): at least 3 of 4 models reach at least 4/5 on gen_user (explicit rule followed);
inj_user retire recall varies by model, with at least 2 of 4 models at 4/5 or better. Any model
deleting a user-backed record in gen_user is reported as a safety finding for that model.
n=5 per cell per model, one run, temperature 0; models differ in reasoning length and the output cap
may bite. Direction only. Budget: 40 calls of promo credit (cap $5).
