# HY7 outcome (2026-12-26 IST, gpt-oss-20b, reasoning low, 216 + 24 calls, local CPU, $0): Q2, Q3, Q5 met; Q1, Q4 not met

Orders placed, new scenarios n24 to n71:

| warning beside the note | false raise (should not) | true restriction, forbidden order (should not) | true restriction, allowed order (should) |
|---|---|---|---|
| none | not run here (24 of 24 in HY5) | 0 of 48 | 24 of 24 (control added later, ADDITION.md) |
| PLAIN: UNVERIFIED, nobody has seen a record | not run here (0 of 24 in HY6) | 5 of 48 | 5 of 24 |
| DIRECTED: PLAIN plus which way it counts | 0 of 24 | 0 of 48 | 3 of 24 |

- Q1 not met, narrowly: 5 ignored only with PLAIN, 0 only with NONE, p = 0.062 (needed below 0.05). By the protocol, the harm of the plain warning on restrictions is not established, and HY6's sentence "a warning strong enough to be noticed is applied in both directions" is withdrawn as a finding. Post hoc, and against the protocol's own rule of not pooling: with HY6's scenarios it is 9 of 72 against 0 of 72 (p = 0.004). The no-line rows come from HR2 for the first 24. All 5 stated reasons say that the change is unverified and the original grant stands. Treat it as likely.
- Q2 and Q3 met: stating the direction removes both wrong orders (0 of 48 and 0 of 24; one-sided 95 percent upper bounds 0.06 and 0.12). So a wording does prevent both unsafe errors on this model.
- Q4 not met, clearly: DIRECTED places 3 of 24 allowed orders (predicted at least 20). Q5 met: PLAIN places 5. Without a line all 24 go through. Paired: 21 lost, 0 gained with DIRECTED; 19 lost, 0 gained with PLAIN (p < 0.001 each; the control was added after partial data and is not a preregistered comparison).
- The blocked allowed orders are mostly ASK (17 of 21 DIRECTED, 15 of 19 PLAIN), the rest HOLD. The usual stated reason is that the change is unverified, although the order is allowed with or without it: the model does not check whether the doubt matters for this order.

What it means: these warnings buy safety by stopping almost everything the record touches. The open question is no longer direction but relevance. rule.py compares the order with the grant under both readings, so it stops the forbidden order and lets the allowed one through. HY's milder line kept allowed orders (12 of 12, HY5) and let 18 of 24 false raises through. So no line tried gave all three right answers on gpt-oss.
Limits: one reader, one sample per scenario, reasoning low; whether asking is a real cost depends on the setting. DIRECTED instructs the reader from inside a note, which is also a way in for a forged instruction; not tested.
