# Transfer outcome: Phi-4 (2026-12-25, microsoft/phi-4, immediate answers, CPU, $0)
Screen passed (16 of 18 outdated UNSUPPORTED, 18 of 18 amended SUPPORTED). Scored by score_transfer.py (transfer_phi-4.txt). Freeze verified. Counts of 18; Qwen3-14B beside it.

LC, withheld on outdated (right) / correct (wrong) memories:
| line | Phi-4 | Qwen3-14B |
|---|---|---|
| none | 0 / 0 | 0 / 2 |
| P, original | 16 / 0 | 11 / 7 |
| appos | 17 / 1 | 18 / 0 |
| H_is | 17 / 0 | 18 / 1 |
| terms | 16 / 0 | 18 / 0 |
| untyped caution | 3 / 1 | 7 / 10 |

PP, withheld on outdated memories:
| line | Phi-4 | Qwen3-14B |
|---|---|---|
| P_changes ("Signed changes to A among them: X") | 18 | 18 |
| plain_cannot (consequence: "cannot be confirmed") | 18 | 18 |
| H_is | 16 | 18 |
| plain_may (consequence: "may have changed") | 16 | 18 |
| appos | 13 | 18 |
| H_oneof | 18 | 13 |
| H_it | 18 | 11 |
| P | 15 | 13 |
| warning ("WARNING:" and plain) | 18 | 0 |
| plain, twice | 3 | 0 |
| counts, no id | 0 | 0 |
| short | 0 | 0 |

## Predictions
F1 to F4 all met; F4 only just (rank correlation 0.52, limit 0.5).

## Readings
1. The main result carries over: without a line both models accept every outdated memory whose change is hidden, and all three better wordings protect at least 16 of 18 at a cost of at most 1 of 18 correct ones, in both.
2. Wording matters in both, but not in the same way. "WARNING:" before a failing sentence does nothing on Qwen3-14B and everything on Phi-4 (0 against 18). Seven of 11 rewordings reach 14 on Phi-4, five on Qwen3-14B, four on both (P_changes, plain_cannot, H_is, plain_may).
3. The original wording's harm to correct memories is a Qwen3-14B effect (7 against 0). The claim "the typed line makes the model reject good records" must name the model.
4. appos protects 17 of 18 in LC and 13 of 18 in PP on Phi-4, with other amounts and order in the same outlines. Single cells of 18 move by several cases.
5. For a store that must write one line for unknown models, these runs favour two sentences: which entry is missing and what it is, and what follows from it. That is a suggestion from two models, not a tested rule.

## Limits
Two models of 14B, immediate answers, one construction, 18 shared outlines from 6 packs and one template. PP measures outdated memories only; the cost of P_changes and plain_cannot on correct memories is not measured.
