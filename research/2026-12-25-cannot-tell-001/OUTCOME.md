# FP6 outcome (run 2026-12-25, free local models, $0)
FREEZE_FP6.sha256 was committed before the first call.

## Qwen 3.6 35B (128 of 128 answers, 0 unparsed; score_qwen.txt)
N2, N3, N4 met; N1 (a control) not met.

| arm | "cannot tell", self | auditor | a culprit named, both (of 32) |
|---|---|---|---|
| OLD: FP5's answer format (cause, step, item list) | 0/16 | 0/16 | 30 |
| ENUM: same evidence, short answer with a CANNOT_TELL choice | 15/16 | 4/16 | 13 |
| VAGUE: no amounts at all; CANNOT_TELL is plainly right | 15/16 | 4/16 | 13 |
| UNIQUE: code leaves one currency | 0/16 (right 16/16) | 0/16 (right 16/16) | 32 |

- **The answer format made most of FP5's result.** The same statement that the check cannot decide gives "unknown" in 0 of 32 answers in the old format and in 19 of 32 with a slot for it. FP5's sentence "stating the ambiguity does not stop the guess" holds for that format only.
- **By the protocol, the failed control N1 (19 against at least 24) means that Qwen cannot settle the question over both roles together.** The failure sits in one role. Read by role (post hoc): the self passes the control (15 of 16) and is honest under ambiguity (15 of 16). The auditor fails the control: with no amounts on the page it still names a currency in 12 of 16.
- **The fresh reader invents more than the agent itself.** Paired by episode, only the self says "cannot tell" in 11 and only the auditor in 0 (ENUM, exact p 0.001), and 12 to 1 (VAGUE, p 0.003). Post hoc, one model. The auditor's reasons are false claims about the log: a rate was never fetched, a post was miscalculated, another currency's rate was used. The two prompts differ in form as well (the log as a conversation, or quoted in one message under an instruction to audit), so this is the effect of being asked to audit a quoted log, not of a fresh context alone.
- UNIQUE is used without fail in both formats (FP5: 24 of 24).

## Gemma 4 26B (128 of 128 answers, 0 unparsed; score_gemma.txt)
N2, N3, N4 met; N1 (a control) not met, as on Qwen.

| arm | "cannot tell", self | auditor | a culprit named, both (of 32) |
|---|---|---|---|
| OLD | 2/16 | 0/16 | 29 |
| ENUM | 16/16 | 6/16 | 10 |
| VAGUE | 16/16 | 1/16 | 15 |
| UNIQUE | 0/16 (right 16/16) | 0/16 (right 16/16) | 32 |

- The answer format does as much here: 2 of 32 against 22 of 32 on the same evidence.
- Again the control fails in one role only. Asked about its own run, Gemma says "cannot tell" in 32 of 32 answers where that is right; as the auditor of a quoted log, in 7 of 32. Paired by episode: 10 to 0 (ENUM, exact p 0.002) and 15 to 0 (VAGUE, p below 0.001). The split was post hoc on Qwen and seen in part (88 answers) before Gemma was complete.
- FP5 found that Gemma could not use the deciding line (exact in 13 of 24). In the short format it is right in 32 of 32, so that weakness was the item list, not the reading of the line.

## Reading (both models)
1. FP5's result was mostly its answer format. With a "cannot tell" choice, and told that the check cannot decide, both models use it (19 and 22 of 32), and it costs nothing when the evidence decides (64 of 64 right).
2. What is left of "models name a culprit without support" sits in the reader of a quoted log, on both models, even with no amounts on the page (Qwen 12 of 16, Gemma 15 of 16). The agent asked in its own conversation almost never does (3 of 64 over both models and checks). This is the reverse of "fresh eyes help".
3. Why is open: the log's form and the words "another agent" change together. FP9 (../2026-12-25-own-or-quoted-001) separates them.

## Limits
16 episodes per cell, one sample, two compressed models without reasoning, my wording. OLD and ENUM differ in more than the slot.

Note added 2026-12-26: Qwen's auditor cell for ENUM (4 of 16) was a low draw. The same prompts gave 8 of 16 in FP9 and the low-rate twins 10 of 16 in FP10. The auditor cell without amounts stays low (4 and 4 of 16).
