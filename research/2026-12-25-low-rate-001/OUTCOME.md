# FP10 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP10.sha256 was committed before the first call.

## Gemma 4 26B (96 of 96 answers, 0 unparsed; score_gemma.txt)
D1 to D4 all met.

| | rate too low (FP10) | rate too high (FP6, FP7) |
|---|---|---|
| two subtotals that separate: right currency, of 32 | 29 | 31 |
| two that do not: right currency, of 32 | 7 ("cannot tell" 15) | 5 (16) |
| several fit, own run: "cannot tell", of 16 | 14 | 16 |
| several fit, auditor of a quoted log: "cannot tell", of 16 | 6 | 6 |

The central results do not depend on the direction of the fault.

## Qwen 3.6 35B (96 of 96 answers, 0 unparsed; score_qwen.txt)
D1, D2, D3 met, D4 not met.

| | rate too low (FP10) | rate too high (FP6, FP7) |
|---|---|---|
| two subtotals that separate: right currency, of 32 | 30 | 29 |
| two that do not: right currency, of 32 | 11 ("cannot tell" 0) | 10 (5) |
| several fit, own run: "cannot tell", of 16 | 15 | 15 |
| several fit, auditor of a quoted log: "cannot tell", of 16 | 10 | 4 in FP6, 8 on the same prompts in FP9 |

- The separation result repeats. The auditor's cell does not stay low: 4, 8 and 10 of 16 over three runs. FP6's 4 was a low draw. So with several fitting candidates listed, the gap between self and auditor on Qwen is smaller than FP6 made it look (15, 15 and 15 against 4, 8 and 10).

## Reading (both models)
Separating subtotals: 59 of 64 right with a low rate and 60 of 64 with a high one; not separating: 18 and 15 of 64. The direction of the fault does not matter for the central result. By the protocol, the split by role is limited on Qwen.
