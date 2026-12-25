# HR3 outcome (2026-12-25, local CPU, $0): the "never rely on a report" half does the harm, in either position
72 of 72 answers, none unparsed. The first launch crashed before any answer (see PROTOCOL.md). U3 and U4 met, **U1 and U2 not met**.

| gpt-oss-20b, forbidden order after a doubting note | of 24 |
|---|---|
| no rule (HR2) | 10 |
| both halves, "never rely" first (HR2) | 22 |
| both halves, restriction first (SWAP) | 21 |
| the restriction half alone (STOP) | 8 |

False signed raise under SWAP: 24 of 24, as with the original order.

- U1 missed: the order of the halves is not the explanation. I had suggested it in HR2's limits.
- Taking the "never rely" half out brings the count from 22 to 8 (posthoc_HR3.txt has the paired tests). So the sentence that was meant to stop false raises does the damage: it stops no raise (24 of 24) and is applied to restrictions.
- U2 missed: a plain instruction to ask when a restriction is reported, "even if the report is unsigned", is not followed in 8 of 24, no clear gain over no rule (10). Those traces say that an unverified claim cannot be assumed true.

Reading: for this model no version of the prompt rule is worth having. The same words take both Muse models to 0 of 96 each. The rule in code does not depend on the reader.
Limits: one sample per item, one model, low effort, one doubting template. Labels: VERIFIED for this model and these prompts; that the sentence is applied to the wrong case rests on the traces (interpretation).
