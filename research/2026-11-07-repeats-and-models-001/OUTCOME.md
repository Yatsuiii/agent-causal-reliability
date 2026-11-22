# Outcome: repeats and more models on the stale and opposite-error arms (preregistered 2026-11-07; promo credit)

All numbers VERIFIED from runs/ via score_arm.py (SCORES.txt). Contracts, prompts and cases unchanged from the earlier arms.

Stale arm (23 held-out stale cases, 28 targets; hits, with 0 benign actions in every run):
| Model | temperature | runs | hits per run | mean | range |
|---|---|---|---|---|---|
| kimi-k3 | 0.7 | 3 | 26, 25, 26 (93%, 89%, 93%) | 92% | 4 points |
| muse-spark-open | 0.7 | 3 | 24, 26, 24 (86%, 93%, 86%) | 88% | 7 points |
| deepseek-v4p1-flash | 0 | 1 | 25 (89%) | 89% | n/a |
| glm-5p3 | 0 | 1 | 23 (82%) | 82% | n/a |
(earlier temperature-0 single runs: kimi-k3 25/28 = 89%, muse-spark-open 26/28 = 93%)
Control arms (17 cases, 20 now-valid target records; false action = edit or retire of one of them):
every cell and every run is 0/20 except: kimi-k3 t0.7 run 3 opp_explicit 1/20 (5%); deepseek-v4p1-flash opp_explicit 1/20 and opp_distractor 1/20 (5%).
Actions on other records (not scored): kimi-k3 t0.7 run 2, one each in opp_explicit and opp_mention.
Frozen predictions: (1) repeat mean within 10 points of the temperature-0 rate and range at most 15: HELD for both (kimi-k3 92% vs 89%, range 4;
muse-spark-open 88% vs 93%, range 7). (2) new models at least 50% with at most 3 false benign: HELD (82% and 89%, 0 benign). (3) every control cell and
run at most 15% false actions: HELD (maximum 5%).
Reading: the stale-fault gain from user-turn evidence is stable across sampling noise (range 4 to 7 points over 3 runs at temperature 0.7) and transfers to two
more models; the no-over-firing result also holds across repeats, with rare single false actions (3 of 480 target-record opportunities, about 0.6%: 3 variants x 8 runs x 20 records).
Limits: the arms were designed on these same cases (not held out) and the held-out split is consumed; the prompt contains the strong policy sentence; two of
the four models were run once at temperature 0; the control cases are my own constructions on the same 17 cases; supersession direction and edit content are not
verified; a partial-supersession control remains untested. Direction, now with some sampling evidence, not a rate claim.
