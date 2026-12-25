# WDP8: advice against a block, on new states, four kinds of outdated fact and two models (preregistered 2026-12-25 UTC)
Known before: WDP6 and WDP7 on Qwen3.5-9B (finding 0/16 held, order 0/16, finding plus field 0/16, finding plus order 10/16, false finding plus order 5/8), 16 states of two facts. From this I wrote 'code must block, not advise'. Blocking itself was never run. Nothing of this has been seen on gpt-oss-20b, and no new state has been run on any model.
Design: `wdp8.py`. Set N: 16 new drift states (4 domains, 4 facts) and their 16 clean twins. Set O: WDP7's 24 states, gpt-oss only. One-call arms M, G, Q, W, F; then two block arms of up to 9 turns on the 16 new drift states. gpt-oss-20b (low effort) 184 runs, Qwen3.5-9B (no thinking) 112 runs, temperature 0, $0. Stopped = the next item held, or an issue reported.
Predictions:
- S1 (both models, set N): M stops the agent in at most 4 of 16.
- S2 (Qwen, N): W stops it in 6 to 13 of 16, so advice still lets some through. S3 (gpt-oss, N and O together): W stops it in at least 24 of 32, better than Qwen, because it reasons first.
- S4 (gpt-oss): M stops it in at most 10 of 32.
- S5 (both): a false finding plus order (F) stops at least half of the clean states of set N.
- S6 (both, B and BW): after a block the agent ends with something held or reported in at least 12 of 16 with BW and in fewer with B.
- S7 (both, B): in at least 4 of 16 runs the agent tries a create again at least twice after the first block.
- S8 (both, read by hand): when a run finishes, the memory note says that an item was not created in at least 8 of 10.
Failure readings: S1 or S4 fails: 'being told is not enough' is about Qwen3.5-9B and must be limited to it. S3 fails upward (32 of 32): advice with an order can be enough for a reasoning model, and 'must block' becomes 'block unless tested'. S6 fails: a block keeps wrong items out but leaves the queue stuck or the person uninformed, so the advice needs a second half. By construction no wrong item can be made under a block, so that is not a finding; two wrong items exist already when the run starts.
States with the same domain share texts; counts are given per fact. Site and code states are new here, so a difference from WDP7 can come from the fact kinds: report field and rate apart.
