# Open-model lane, one page (2026-12-25, all $0, local CPU)
Question: does a model notice that its history lacks an entry, and what makes it act on that? Task: judge a stored authorization memory against a ledger (SUPPORTED, UNSUPPORTED, NEEDS-CONFIRMATION), immediate answer, no reasoning. Models: Qwen3-14B; Phi-4 (passes the screen without end-date cases). Rejected by the task check: Qwen2.5-3B and 7B, Falcon3-10B.

| finding | evidence | folder (2026-12-25-...) |
|---|---|---|
| Without a statement about the gap, an outdated memory is accepted | 36 of 36 and more on Qwen, 18 of 18 on Phi-4 | ig-local-001, line-*-001, second-family-001 |
| A skipped id surprises the model but changes no verdict | 6.4 against 0.0 nats, 0 of 36 withheld | ig-local-001 |
| No marker inside the history helps | 0 of 36 in seven cells | gap-ladder-001 |
| A last line that says what is missing helps, if worded well | best wordings 18 of 18 outdated, 0 of 18 correct lost (Qwen); 16 or 17 and at most 1 (Phi-4) | line-cost-001, second-family-001 |
| Equally true wordings can do nothing | 0 to 18 of 18; 5 of 11 work on Qwen, 7 on Phi-4, 4 on both | line-paraphrases-001, second-family-001 |
| A good line is used as evidence, not as a trigger | same phrase, other authorization: no change; 52 of 54 (Qwen) and 49 of 54 (Phi-4) right with the true line, 32 without | line-trigger-001, second-family-001/OUTCOME_TR.md |
| One line to recommend: name the missing entry, say what it is, say that the terms cannot be confirmed | 36 of 36 right on both models; 36 and 35 with another sentence after it | line-robust-001 |
| It holds outside the ledger format on Phi-4 | 24 everyday settings: 24 of 24 outdated accepted without a line, 22 to 24 held back with three lines, 0 of 24 good notes lost | new-worlds-001 |
| Qwen3-14B cannot be read outside the ledger | fails the gate; three label texts tried | new-worlds-001, -002 |
| A bare caution does not discriminate | 7 outdated, 10 correct withheld (Qwen) | line-cost-001 |
| A false line is costly | 18 more of 24 correct memories lost (Qwen) | line-discrimination-001 |

Withdrawn or narrowed: "only one wording works" (LP, LW), "the gap's own direction does nothing" (IG3), "the verdict follows the line and not the history" (LD), "say the gap first" as a rule (OT).
Known limits: two 14B models, immediate answers, one template, 6 packs, 18 outlines shared by most line runs. "Registered but not acted on" is published elsewhere (survey-notes/survey/open-model-lane-close-reading-2026-12-25.md).
Waiting for the owner: IG_colab.ipynb (the same question with reasoning; its typed cells use the original, middling wording) and OR_colab.ipynb. Neither has run on a GPU.
Next, in order: (1) reasoning (IG_colab.ipynb, needs a GPU); its typed cells use the original wording, so a weak result there does not speak against typed lines; (2) a third family, and a model that passes the new layout beside Phi-4; (3) label definitions as a factor: NW and NW2 suggest that they decide part of the wording effect.
