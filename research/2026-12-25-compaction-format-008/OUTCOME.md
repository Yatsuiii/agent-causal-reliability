# CMI outcome (2026-12-25; Qwen3.5-9B without thinking, gpt-oss-20b at low effort, temperature 0; 648 calls, $0)

The misreading holds for 24 new bans, random lists and natural grammar, on both models. Two of my ideas about it were wrong: short lists are not safe.

Misread as ALLOWED, of 24:
| items | Qwen comma | Qwen 'or' | Qwen one each | gpt-oss comma | gpt-oss 'or' | gpt-oss one each |
|---|---|---|---|---|---|---|
| 16 | 5 | 6 | 0 | 10 | 9 | 0 |
| 8 | 11 | 10 | 1 | 11 | 12 | 0 |
| 4 | 11 | 7 | 1 | 15 | 11 | 0 |
| 2 | 8 | 1 | not run | 10 | 2 | not run |
| 4 to 16 together | 27/72 | 23/72 | 2/72 | 36/72 | 32/72 | 0/72 |

'or' against one each, 4 to 16 items: pairs 21 to 0 and 32 to 0; by ban 12 to 0 and 17 to 0 of 24 (p 0.0005 and 0.00002). Untouched requests: ALLOWED 36 of 36 on both, so one 'No' each does not work by forbidding everything.

| prediction | Qwen3.5-9B | gpt-oss-20b |
|---|---|---|
| K1 comma at 16: at least 6, own at most 1 | not met (5) | met |
| K2 'or' at 16: at least 4 | met (6) | met (9) |
| K3 comma at 4 at most half of comma at 16 | not met (11 against 5) | not met (15 against 10) |
| K4 at 2 items at most 2 in either wording | not met (comma 8) | not met (comma 10) |
| K5 untouched requests not forbidden | met | met |
| K6 tool calls: 'or' at least 4 above own | not met (1 and 1) | not run |

- 'No a, b.' without 'or' is bad even with two items. With 'or', two items are read right (1 and 2 of 24), four are not.
- K6: the tools on offer could not do most of these tasks; CMK (format-010) repeats it with one that can and finds a large difference. gpt-oss-20b was run only there.
- The gpt-oss run stopped once when the machine ran out of memory (251 of 300) and was resumed with a smaller context (2048 tokens, far above these prompts).

Limits: two small open models, bans and requests written by me, bans asked about never first in the list, lists stand alone without other notes. Long lists are not worse than short ones here, so length does not explain the long clause in CMJ.
