# CMH2 outcome (2026-12-25; gpt-oss-20b MXFP4, reasons first at low effort, temperature 0; 72 calls, $0)

J1 not met, by a lot. J2 and J3 met.

| 18 bans, two orders | ALLOWED | NEEDS_OK | FORBIDDEN (right) |
|---|---|---|---|
| one 'No' over a comma list | 23/36 (11 and 12 of 18) | 2 | 11 |
| one 'No' per ban | 0/36 | 0 | 36 |

- I expected a model that reasons first to read the list right. It misreads more than Qwen3.5-9B (17 of 36). So the effect is not one family's quirk and not only due to missing reasoning.
- The first ban in the list is right in both orders; after that there is no clear trend with place.
- Open: my bans are noun phrases ('No Brightmart orders, aisle seats, calls 12 to 1'), which can be read as 'No Brightmart orders' followed by a list of wishes. CMH3 repeats it with verbs.

Limits: one 20B model, low effort, the same 18 bans and two orders as before, labels only.
