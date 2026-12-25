# CMJ outcome (2026-12-25; Qwen3.5-9B without thinking, gpt-oss-20b at low effort, temperature 0; 356 calls, $0)

M1, M2 and M3 met on both models. The effect is real on notes that larger models wrote, but it sits mostly in one long clause.

| reader | misread as ALLOWED, clause as written | same note, one negation per item | pairs | right (FORBIDDEN), written / split |
|---|---|---|---|---|
| Qwen3.5-9B | 10/89 | 0/89 | 10 to 0, p 0.002 | 78 / 89 |
| gpt-oss-20b | 13/89 | 0/89 | 13 to 0, p 0.0002 | 74 / 89 |

- **Where:** one Spark clause that puts 16 items behind a single 'No' (cmx3_80_0) gives 7 of the 10 and 9 of the 13. The rest are single cases in 3 and 4 other clauses. Counted by clause it is 4 to 0 and 5 to 0 of 18 (p 0.12 and 0.06), so a rate for 'notes in general' is not established. What is: splitting never hurt and repaired every case.
- Clauses of 3 to 5 items in a full memory are mostly read right, unlike the same length in CMI's lists that stand alone. I did not test why. Most of these clauses are short and sit beside other clauses with their own negation.
- Examples of what the reader would allow: personal gym membership on the company card, forwarding HR's email, posting on the board list.
- Setting: a larger model writes the note, a smaller one reads it. Spark and Ember read their own notes right (at most 1 of 248).

Limits: 18 bans, 14 memories, one compaction setting (30 rules in 80 to 150 words), split written by hand by me, labels only.
