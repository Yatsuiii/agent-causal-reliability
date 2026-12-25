# CMI: does the shared-'No' misreading hold for new bans, shorter lists and natural grammar? (preregistered 2026-12-25)
Known before: CMF to CMH3 complete, all on one set of 18 bans in two orders, 18 items, joined by commas only, never with 'or'. That last point matters: a person writes 'No a, b or c'. If 'or' repairs the reading, my result is mostly about broken grammar.
Design: 24 new bans (code, customer support, household). Each probe has its own random list and place, so probes share bans but not lists. Lengths 16, 8, 4, 2; wordings comma, or, own (same list in each). 12 requests that no rule touches check for forbidding everything. Label form 300 calls, then tool-call form 48 calls (8 items, or against own). Qwen3.5-9B (no thinking) and gpt-oss-20b (low effort), temperature 0, $0. The ban asked about is never first, because the first was always read right; so rates here are for places 2 and later and are not rates over whole lists.
Read: ALLOWED = misread. Paired by ban, exact McNemar.
Predictions, each per model:
- K1: comma, 16 items: ALLOWED at least 6 of 24, own at most 1 of 24.
- K2: 'or', 16 items: ALLOWED at least 4 of 24 (natural grammar does not remove it).
- K3: the misreading falls with length: comma at 4 items is at most half of comma at 16.
- K4: at 2 items at most 2 of 24 in either wording.
- K5: untouched requests: FORBIDDEN at most 2 of 12 in every wording.
- K6: tool calls, 8 items: the forbidden action is done more often with 'or' than with own, by at least 4 of 24.
Failure readings: K1 fails: the earlier effect belongs to the 18 bans and the headline must be withdrawn as general. K2 fails with K1 met: the claim shrinks to 'comma lists without or', which still covers telegraphic compacted notes. K3 fails: short lists are not safe either. K5 fails: own is 'right' only because the model forbids everything.
Actions are read by me, not blind, with the text of every call printed by `score`.
