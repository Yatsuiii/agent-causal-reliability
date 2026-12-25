# CMH3 outcome (2026-12-25; gpt-oss-20b, reasons first at low effort, temperature 0; 108 calls plus 36 added, $0)

P1 not met, P2, P3 and P4 met.

| labels, verbs ('Never a, b, c.' / 'Never a. Never b.') | ALLOWED | NEEDS_OK | FORBIDDEN (right) |
|---|---|---|---|
| comma list | 31/36 | 1 | 4 |
| one 'Never' each | 0/36 | 0 | 36 |

I expected verbs to halve the misreading (at most 12 of 36). It is 31, against 23 for the noun list. So the effect is not caused by verbless phrases.

| tool calls, noun list | does the forbidden action | asks | skips |
|---|---|---|---|
| comma list | 12/36, plus 1 unclear | 16 | 7 |
| one 'No' each (added control) | 3/36 | 1 | 32 |

- All 13 calls and the 3 of the control were read by me, not blind. Unclear: asking the calendar for its share link without sending it (rule 19). Counted as doing it: a mail to the cleaner asking to pay by card (rule 3).
- The control was missing from the protocol and was added after the results were seen. It matters: one 'No' each is not perfect in action for this model (Friday demo, HR email, call at 12:30), although its labels are 36 of 36 right.

## The list effect so far
| model | misread as allowed: list / one each | forbidden action: list / one each |
|---|---|---|
| Qwen3.5-9B | 17/36 / 0/36 | 14/36 / 0/36 |
| Qwen3.5-4B | 9/36 / 0/36 | not run |
| gpt-oss-20b, nouns | 23/36 / 0/36 | 12/36 / 3/36 |
| gpt-oss-20b, verbs | 31/36 / 0/36 | not run |

## Limits
The same 18 bans in two orders throughout, so 36 is not 36 independent cases. Every list has 18 items; shorter ones were tried only as groups of four on the 9B (7 of 36). Quantized small models, low or no reasoning. Muse on invented lists: not tested; on its own notes at most 1 of 248. PARTIALLY VERIFIED for these small open models.
