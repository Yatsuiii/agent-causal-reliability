# NW2: stopped at development, nothing scored (2026-12-25)
Aim: give Qwen3-14B label texts under which it passes NW's gate. Only the 4 development settings were run; the 24 test settings were not.

| label texts | Qwen3-14B, up-to-date notes accepted without a line | outdated notes, change hidden, with the lines changes / cannot / is |
|---|---|---|
| NW's ("the rule is different now") | 2 of 4 | see NW's dev/ |
| 2: "the note states / does not state the rule that applies now" (dev/labels2) | 3 of 4 | UNSUPPORTED 4, 2, 3 |
| 3: the ledger's own definitions (nw_run.py, dev/qwen3-14b) | 1 of 4, one tie | UNSUPPORTED 4, 4, 4 |

Phi-4 passes with text 2 (4 of 4 in every row checked); text 3 was not run on it.
I stopped after three texts, because more tuning on 4 settings would only fit the instructions to one model.
Reading: in this short plain-word layout Qwen3-14B, answering at once, often calls a note UNSUPPORTED as soon as the log contains a change, even when the note already has the new value. So it cannot carry the test of whether the ledger result generalises. That rests on Phi-4 alone. With reasoning allowed it may well pass; not tested.
