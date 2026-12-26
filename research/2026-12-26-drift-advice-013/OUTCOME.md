# WDP10 outcome (2026-12-26 UTC; 16 sessions per model, temperature 0, $0)

U1, U2 and U3 met.

| wrong items made, of 48 | no line (WDP9 A) | order shown after a confirmation (WDP9 W) | order shown at every step |
|---|---|---|---|
| gpt-oss-20b | 44 | 15 | 0 (all 48 held) |
| Qwen3.5-9B | 48 | 22 | 14 (34 held; 8 of 16 sessions clean) |

- On gpt-oss-20b a line that stays does what a block does here. My sentence 'a check in code must block' is too strong as a general rule; it holds for Qwen3.5-9B, where even the lasting order lets 14 of 48 through.
- Which of the two an agent is cannot be read off one test of one action: WDP8 showed gpt-oss stopped 32 of 32 times and WDP9 still found 15 wrong items.
- The price of obedience: gpt-oss follows a false order 24 of 24 times (WDP8), so a lasting false line would presumably hold its whole queue. Not run.
- For design: block where possible and name the way out; where only a message is possible, repeat it at every step until the state is clean, and test it over a whole session.

Limits: as WDP8 and WDP9; two small open models, 16 states, warnings always right here.
