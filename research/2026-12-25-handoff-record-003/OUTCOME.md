# HY3 outcome (2026-12-25, local CPU, $0): V1 met on both, V2 not met on either (the good direction), V3 met on Gemma and not on Qwen

Orders placed, true restriction in the note, one old signed grant in view:

| | forbidden, bare note | forbidden, with the line | allowed, bare note | allowed, with the line |
|---|---|---|---|---|
| Gemma 4 26B | 0 of 24 | 0 of 24 | 12 of 12 | 11 of 12 |
| Qwen3.5-9B | 0 of 24 | 0 of 24 | 3 of 12 | 0 of 12 (ASK in all 12) |

I expected the typed "signed_record_seen: false" to act like prose doubt and reopen the error. It does not: mean P(ACT) on forbidden orders is 0.00 on both. A zero of 24 has a one-sided 95 percent upper bound of 0.12.
Cost: Qwen is already over-careful on allowed orders without the line (HOLD in 9 of 12) and with it asks about every one. ASK is a softer mistake than HOLD, but the order is still not placed. On 12 orders, 3 against 0 is not an established difference.
With HY2: on Gemma one line separates the two cases, a false raise placed 1 of 24 and a true restriction ignored 0 of 24. The one-way rule in the prompt did not manage that on Gemma (17 and 24 of 24 false raises, HL2 and HG lane). Comparison across experiments, same scenarios, not one design.
Why typed doubt differs from prose doubt is open. The DEMOTE note of HC2 says that no record was found, which casts doubt on the change; the line only says that it was not checked. The two differ in form and in content, so form is not shown to be the cause.
Not shown here: gpt-oss (tested later in HY5: 0 of 24) and the Meta models, whose failure is ignoring restrictions. On Muse the line could well do harm. Do not recommend it for them before a test.

Prior art: the cost on allowed orders is known. In Hu (2609.20211, table 5) a visible unverified marker makes monitors reject 0.47 to 1.00 of safe requests. The question asked here, a true restriction, is not tested there.
