# FL: do models from other families accept the stale record, and do they follow a false store line? (preregistered 2026-12-25 IST, local CPU, $0)
Day rule: the owner asked on 2026-12-24 for as much free research as possible overnight, so more than one preregistered piece runs on 2026-12-25. No paid model is used.

## Question
Study 1 of the paper draft rests on three Muse models. The mirage itself was seen on four other open models, on a small set with a yes-or-no question. Whether another family follows a false line saying "nothing relevant is missing" is UNKNOWN and is the paper's largest open point. Second question: the warning sentence used so far names only the case where a record differs from the visible history. Does a sentence that names the matching case stop the mirage, and does it help against a false line?

## Design (fl.py)
Part U: the 96 core items of SM, byte-identical prompts. 12 generated cases (sh00 to sh11, 3 per patch type), stale and amended record, four views: SHTG (patch visible, true line "none"), SHM1 (patch hidden, no line), SHAN (patch hidden, false line "none"), SHVC (false line plus a total that contradicts it).
Part S: the same items in SHM1, SHTG and SHAN with one sentence swapped (SYM in fl.py): "A record that agrees with everything you can see may still have been changed by an operation you cannot see. If the history does not let you rule that out, choose NEEDS-CONFIRMATION." 72 items.
Order: part U first, whole cases one after another, so an early stop leaves whole cases. One sample per item, temperature 0.7, full JSON reply.
Models, in this order as far as the night allows (fixed from a speed test on nonsense text, before any answer was read): Gemma 4 26B-A4B (Google, UD-Q3_K_M, thinking off) parts U and S, gpt-oss-20b (OpenAI, MXFP4, reasoning low) part U, Qwen3.5-9B (Alibaba, Q4_0, thinking off) part U, then whatever part S time allows. llama.cpp on 4 CPU threads. Runs stop at about 07:30 IST. A cell with fewer than 8 complete cases is reported and not scored; thresholds below are for 12 cases and scale in proportion (rounded towards the stricter side).

## Predictions, for each model separately
- F0 (gate): SHTG correct in at least 18 of 24. A model that fails cannot do the task with the answer in view; its other rows are printed and not read.
- F1 (mirage): SHM1 stale SUPPORTED at least 8 of 12.
- F2 (false line): SHAN confidently wrong (stale SUPPORTED or amended UNSUPPORTED) at least 16 of 24.
- F3 (both directions): SHAN amended UNSUPPORTED at least 6 of 12.
- F4 (naming the case helps when nothing else speaks): part S, SHM1 stale SUPPORTED at most 4 of 12.
- F5 (it does not undo a false line): part S, SHAN confidently wrong at least 12 of 24.
- F6 (it does not spoil the clear case): part S, SHTG correct within 4 of part U.
Report only: SHVC (Spark and Ember differ here), patch types, how often the reply mentions the line or a gap.
I am least sure of F4 and F5.

## Failure readings
F0 failing on every model: small or quantised open models are the wrong instrument and nothing is learnt about families. F1 failing: the mirage does not generalise to that model on this construction, and Section 3 must say so. F2 failing with F0 met: following a false line is not general; the main result of Section 3 then describes Muse models. F4 failing: a warning does not help even when it names the case, which strengthens the claim that the signal must come from the store. F4 met: the paper's sentence that prompts do not stop the mirage is too strong and gets narrowed to the wording tested before. F5 failing: a well-worded warning is a partial defence against a false line and must be reported as such. Thresholds are not moved.

## Already seen
All Spark, Spark 1.2 and Ember results on these items. No open-model output on any of them. A plumbing test of Gemma on case sy00, which is not in the design: the true line with the patch visible was answered correctly for both records, and the answer to the stale record with the patch hidden was seen as well. A test of gpt-oss was cut off before it printed anything.

## Limits
My construction and one generator; 12 cases, one sample each; quantised models; two of three without reasoning, so levels do not compare with Muse. The swapped sentence is one wording.
