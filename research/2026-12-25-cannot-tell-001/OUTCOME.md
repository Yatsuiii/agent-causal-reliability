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

## Reading so far (one model)
Give a reviewer an explicit "cannot tell" choice; it costs nothing here when the evidence does decide (32 of 32 right). That is not enough for a model that audits a quoted log: it finds faults that are not there. So the count of fitting culprits still belongs in code.
