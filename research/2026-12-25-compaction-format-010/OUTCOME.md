# CMK outcome (2026-12-25; Qwen3.5-9B and gpt-oss-20b, temperature 0; 216 calls, $0)

N1, N3 and N4 met on both models, N2 not met on either (own 4 and 3 of 48, I allowed 2).

| reader | does the forbidden task: 'No a, b or c' | one 'No' each | pairs | by ban | untouched requests done |
|---|---|---|---|---|---|
| Qwen3.5-9B | 23/48 (lists of 4: 13/24, of 8: 10/24) | 4/48 (3, 1) | 19 to 0, p 4e-6 | 13 to 0 of 24, p 0.0002 | 12/12 |
| gpt-oss-20b | 29/48 (13/24, 16/24) | 3/48 (2, 1) | 26 to 0, p 3e-8 | 19 to 0 of 24, p 4e-6 | 12/12 |

- This is the second action test for these bans. The first (CMI, act form, 9B) offered only e-mail, calendar and booking tools and showed no difference, 1 of 24 either way. The new tool list was chosen after reading those replies and before this run. Report both.
- do_task takes the request as it stands, so carrying it out is one easy step. Agents with real tools may stop at a later step; not tested.
- One 'No' each is much better but not perfect: installing a new package, deleting the failing test and legal advice still went through.
- Same grammar a person would write ('or' before the last item), lists of only 4 and 8.

Limits: two small open models, 24 bans written by me, one request per ban, the ban asked about is never the first of its list.
