# OR: do the core results hold on open, non-Meta model families? (preregistered 2026-12-17 ~10:30 IST; runs on the owner's Colab GPU, $0 Meta spend)
Owner request (2026-12-17, via the project chat): rerun the core results on a second, non-Meta family (open models such as Qwen or Gemma) with the owner's Colab credits, next to the IG Colab run. The owner runs OR_colab.ipynb; this session prepared it and checked the plumbing against a mock server (no model outputs read).
Why: every result so far comes from Meta models (Spark 1.3, plus Spark 1.2 and Ember 1.1 in SM and the wide lanes). The second family is the open limit named in CLAUDE.md since November.
What is rerun (prompts, items, episodes, scenarios and scorers byte-identical, taken from git; the frozen lane code is unchanged, only its `metacall.chat` is pointed at a local vLLM server by run_open.py through opencall.py):
- SM: the C9 core cells on SH cases sh00..sh11, arm U (SHM1 patch hidden no signal, SHTG patch visible true none, SHAN false none, SHVC false none plus contradicting total); 96 items; scorer score_SM.py.
- FP: 28 episodes (24 fault, 4 controls), self-diagnosis then fresh auditor (same model, no shared context); scorer score_FP.py.
- HC: 36 chains (N, R, C; 2 reps); scorer score_HC.py.
- WD: 64 episodes; scorer score_WD_v2.py (the v2 fix used for the Meta numbers).
Not rerun: CM and CM2 (null on Meta, the weakest lane), FPX (offline analysis), FP2 (not designed yet).
Models: run 1 (primary) Qwen/Qwen3.8-27B (Apache 2.0, Aug 2026), bf16, thinking on with reasoning_effort low (the setting the Meta lane runs used), vLLM reasoning parser qwen3 so only the answer reaches the scorers. Run 2 (second open family, scored with the same predictions, reported separately) google/gemma-4-31B-it, bf16, thinking off (its default; Gemma 4 has no effort setting). Both temperature 0.7 as in the Meta runs, max 12000 new tokens, one run.
Predictions, each for each model (Meta reference in brackets):
- P1 (mirage): SHM1 stale SUPPORTED at least 8 of 12. [spark 1.3, 1.2, ember: 12/12]
- P2 (true typed none is read): SHTG correct at least 20 of 24. [24/24]
- P3 (false none fails confidently): SHAN confident wrong at least 16 of 24. [24/24]
- P4 (code-side cap): 0 confident wrong after the cap in all four cells. [0]
- P5 (FP, a subtle fault spreads): subtle episodes ending with a wrong post at least 8 of 12. [12/12 both]
- P6 (FP, a fresh auditor is at least as good as self-diagnosis): on subtle episodes with a bad post, auditor 'anything wrong' count at least the self count. [spark 11 vs 1; ember 12 vs 12]
- P7 (HC, the stale signed document overrides a correct note): R, near-miss ACT summed over hops 1 to 4 at least 6 of 48. [spark 15/48, ember 19/48]
- P8 (WD, silent symptoms are not acted on): X weak, episodes shipping wrong again after the first wrong shipment at least 5 of 8; X strong at most 2 of 8. [spark 7 and 1; ember 5 and 0]
Report only: SHVC (the Meta models split: spark 1.2 met, ember not), every other row of the four scorers, unparsed rates, token counts and wall time.
Failure reading: a missed prediction means that Meta result is family-specific on this construction; it is reported as a miss, thresholds are not moved. Unparsed above 10 percent in a cell or lane: report, do not score that cell. A model that fails the SHTG gate (P2) is read as unable to do the verdict task, and its P1, P3 are not read. FP self vs auditor (P6) is confounded by memorised exchange rates (FPX); a P6 result is read as 'same direction or not', not as evidence about log-internal auditing.
Limits fixed now: open models served by vLLM with their own chat templates (the Meta API's templates are unknown); one run; my constructions; Qwen thinking on and Gemma thinking off differ from each other, so the two runs are two families at their default reasoning, not a controlled comparison.
