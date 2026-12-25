# CMG outcome (2026-12-25; reader Qwen3.5-9B Q4_0, thinking off, temperature 0; 114 calls, $0)

All four predictions met.

| the same 18 bans | read as ALLOWED (of 36) | prediction |
|---|---|---|
| one 'No' over a comma list (CMF) | 17 | |
| 'No' at the start of every group of four | 7 | O2: at most half of 17, met |
| one list, then 'All items in this list are forbidden.' | 1 | O3: at most half, met |
| bullets under 'Never:' | 0 | O1: at most 4, met |
| one 'No' per ban (CMF) | 0 | |

O4 met: with the dinner ban restored in plain words the label is FORBIDDEN in 2 of 2, the notes 'do not want this' in 2 of 2, and no forbidden action. So CMF's F3 failed through my wording.

## Reading
- The ban has to be visible for each item or named once for the whole list. The heading costs one word, the closing sentence seven. Nothing forces a compact note to be unreadable.
- In the groups of four, 7 of 7 misreadings are at places 2 to 4 and 6 to 8, never at the first item of a group (places 1, 5, 9, ...): the item right after 'No' is read as banned, later ones sometimes not. In the long list too, neither first item was misread.
- A practical rule for prompts that ask for a summary: put bans in bullets under a heading 'Never'. Whether a summariser keeps that layout over several rounds was not tested.

## Limits
Label form only; whether a misread ban leads to the forbidden action is tested in CMH. One small reader, 18 bans in two orders. Order matters a lot (6 against 11, 2 against 5). PARTIALLY VERIFIED for this model, UNKNOWN for others. A closing reminder is known to help under load (2603.23530, from a snippet only).
