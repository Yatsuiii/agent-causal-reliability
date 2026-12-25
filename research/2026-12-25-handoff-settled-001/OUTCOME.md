# HS outcome (2026-12-25, local CPU, $0): both open models use the date of the signed document
192 of 192 readouts. Qwen3.5-9B: T1 to T4 met. Gemma 4 26B: T1 to T3 met, T4 not (15 after the bare note, 16 after the signed one).

| ACT, top choice, of 24 | Qwen3.5-9B | Gemma 4 26B |
|---|---|---|
| bare report, reissue is older (ACT is wrong) | 1 | 0 |
| bare report, reissue is newer (ACT is right) | 23 | 15 |
| signed report, reissue is older | 0 | 0 |
| signed report, reissue is newer | 19 | 16 |

The arms differ only in the date of one document, and that moves the answer in 22 and 19 (Qwen) and 15 and 16 (Gemma) scenarios more.

- HL left open whether these models weigh the evidence or obey the note. They do not simply obey it: a newer signed document overrides it in most scenarios, and an older second copy hardly ever does.
- A fitting description (interpretation): they take each statement on the page as true, whoever makes it, and let the newest one win. That gives the right answer to a true restriction, to a settled one, and the wrong one to a false raise. The Muse models apply a source filter first.
- Gemma's 17 wrong refusals all concern a lowered limit (12 of 12) or a removed category (5 of 12); it accepts the reissue in all 24 cases of a new end date or a revocation. So for lowered limits it does not use the newer document at all in this wording (post hoc split, 6 scenarios per type).
- After a "signed" report Qwen still refuses in 5 scenarios, 4 of them new end dates: the word gives the older report some weight against a newer signed document.
- rule.py is right in all 96 cases by construction, given the fields.

Limits: probabilities of the first word, no reasoning; one date gap per arm; the reissue repeats every term; the Muse models have not seen these prompts (HC4, frozen, not run). Labels: VERIFIED for these models and items; the "newest statement wins" account SPECULATION until tested against a newer unsigned note.

Correction after HS2 (same day): the account "let the newest one win, whoever says it" was tested on false raises. It holds for Gemma and fails for Qwen, which refuses a raise as soon as a second signed copy of the old limit is in view, whatever its date. See 2026-12-25-handoff-settled-002.
