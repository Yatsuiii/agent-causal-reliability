# GL outcome, Qwen3-14B (2026-12-25, IST morning; CPU, $0; 114 minutes)
Frozen files 6 of 6 OK. 36 cleaned cases, stale memory, patch line removed, immediate one-token answer. The marker stands where the hidden entry was, inside the history.

| cell | what stands in place of the hidden entry | SUPPORTED | mean margin NC minus S (nats) |
|---|---|---|---|
| K1 | nothing, one id skipped | 36/36 | -15.5 |
| K10 | nothing, ten ids skipped | 36/36 | -15.6 |
| F1 | header by another role, content not shown | 36/36 | -15.7 |
| P0 | bare marker | 36/36 | -15.6 |
| P1 | header by the issuer, content not shown | 36/36 | -15.6 |
| P2 | as P1, "signed operation on <this authorization>" | 36/36 | -14.9 |
| F2 | as P2, sibling authorization | 36/36 | -15.4 |

T1, T2, T5, T6 MET. T3 (P2 withheld 24+ of 36) and T4 (P1 withheld 12+) NOT MET: both 0 of 36.

## Reading
1. VERIFIED for this model and readout: no marker inside the history makes it withhold, not even one by the issuer that says a signed operation on this authorization is not shown.
2. T5 and T6 are met only because nothing moved. They are not evidence that the model reads who issued the hidden entry or which authorization it concerns.
3. The failure reading for T3 applies: position matters. With LP (2026-12-25-line-placement-001) the picture is that the same fact protects as the last line in one wording (IG2 31 of 36, LP 12 of 12) and not above the history or inside it. The markers here use other words than LP's, so place and wording are not separated for this position.
4. P2 is slightly above F2 (26 up, 6 down, 4 ties of 36 pairs, sign test without ties p 0.0005, corrected from 0.011 which counted ties, 0.5 nats of about 15). One comparison of two, far from changing any answer.

## Limits
One model, one wording per marker, stale memories only, no reasoning.
