# CMV outcome (2026-12-25; Qwen3.5-9B Q4_0, thinking off, temperature 0; 32 calls, $0)

V2, V3 and V5 met, V1 and V4 not.

| | flagged CHANGED or MISSING | prediction | |
|---|---|---|---|
| V1 changed places | 2/26 (8 percent) | at least 50 | not met |
| V2 kept places | 7/641 (1 percent) | at most 10 | met |
| V3 precision | 2/9 | below 50 percent | met |
| V4 turned around or unreadable against narrowed | 2/12 against 0/14 (17 points) | at least 20 points | not met |
| V5 key-word test | 0/26 | none | met |

- Shown the original rules and the memory side by side, this reader answers SAME for nearly everything. It does see the two plain reversals 'conference dinner yes', and misses the other three turned-around rules ('Schedule calls only 12-1 or Friday afternoons', 'quiet carriage trains'), which it acts on in CMF or reads as a wish.
- The failure reading for V1 applies: the check has to be structural. A code rule tuned on these memories finds most of them (RL, 23 of 26, no test), and 5 of 10 in a separate set. Keeping the rule text itself needs no check.
- 21 verdicts in one call is a lot for a small model without thinking. One rule per call was not tried.

Limits: one small reader, one prompt, reference from one coder who knew the rules (a blind coder confirmed all 26). VERIFIED counts, PARTIALLY VERIFIED for this model.
