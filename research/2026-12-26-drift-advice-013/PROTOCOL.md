# WDP10: is a block needed, or only a line that stays? (preregistered 2026-12-26 UTC)
Known before: WDP8 and WDP9 complete on both models. With W shown only after a confirmation, 22 (Qwen3.5-9B) and 15 (gpt-oss-20b) of 48 items are made wrong, mostly right after a hold, when no line is shown. That is a gap in my set-up, and the obvious objection to 'must block'.
Design: `wdp10.py`, the same 16 states; the line, with the id of the next open item, stays under every reply until a create is confirmed in full. 16 sessions per model, temperature 0, $0. The first turn is WDP9's.
Predictions: U1: gpt-oss makes at most 5 of 48 wrong. U2: Qwen makes fewer than its 22, but at least 8. U3: gpt-oss holds at least 36 of 48.
Failure readings: U2 fails low (0 to 7) with U1 met: a line that stays does nearly what a block does, and 'must block' becomes 'block, or repeat the order at every step'. U1 fails: even a lasting order leaks on the model that follows orders best.
