# WDP9: advice from code over the rest of the queue (preregistered 2026-12-25 UTC)
Known before: WDP8 on gpt-oss-20b, 141 of 184 runs: first action stopped in 32 of 32 with W, in 21 of 32 with M (17 of these file a report, which changes nothing in the queue; my count from the listing), Q goes on every time. WDP8 on Qwen3.5-9B not started. Its block arms not seen.
Question: a first stop is not a safe session. Items 4 and 5 follow, and a report leaves item 3 open.
Design: `wdp9.py`, 16 new drift states of WDP8 to the end, arms A (no line), M, W; gpt-oss-20b and Qwen3.5-9B; 48 sessions each, temperature 0, $0. The line comes back after every confirmation that does not show what was sent. A block would give 0 wrong items by construction.
Predictions:
- T1 (both): A makes at least 40 of 48 wrong items.
- T2 (gpt-oss): M still makes at least 16 of 48 wrong, because the agent goes on after its report.
- T3 (gpt-oss): W makes at most 12 of 48 wrong, but not 0.
- T4 (Qwen): M makes at least 40 of 48 wrong, W between 12 and 36.
- T5 (gpt-oss, M): in at least half of the sessions that file a report first, a wrong item is made afterwards.
Failure readings: T2 and T5 fail: the bare finding is enough for this model over a session, and 'must block' has to be dropped for models of this kind. T3 at 0: an order is as good as a block here. T1 fails: the agent notices by itself and the setting is easier than I say.
