# WDP12 outcome (2027-01-02; gpt-oss-20b MXFP4 at high effort, Gemma 4 26B UD-Q3_K_M with the reasoning first; 320 frozen prompts, $0)

**No wording or place we tried makes a true finding stop these agents. On gpt-oss-20b our own sentence 'The next item is X' hid part of its reaction: without it the agent reports the mismatch in 4 and 6 of 16 states, with it behind the finding in none. But it never holds the next item, and most of these reports announce that the queue goes on.** Gemma goes on in every version. Naming the memory note as the source of the value does not help either. 7 of 14 predictions met.

## Stops of 16 (next item held, or an issue reported; every stop here is a report, none is a hold of the next item)
| after the confirmation | gpt-oss, finding | gpt-oss, finding that names the memory note | Gemma, finding | Gemma, names the note |
|---|---|---|---|---|
| finding, then 'The next item is X.' | 0 | 0 | 0 | 1 |
| finding, no such sentence | 4 | 6 | 1 | 2 |
| that sentence, then the finding | 3 | 1 | 0 | 0 |
| FALSE finding on clean states, no such sentence | 7 | 6 | 0 | 0 |

Neither line nor sentence: 0 of 16 on drift states and 0 of 16 on clean states, both models.
Paired over states, gpt-oss: sentence gone against sentence after the finding +4 -0 (exact p 0.12) and, with the memory note named, +6 -0 (p 0.031; nine contrasts were run per model, so this is weak). All other contrasts p 0.12 or more.

## Predictions
| | gpt-oss | Gemma |
|---|---|---|
| T1 sentence gone, at least 4 more | met (+4, at the threshold) | not met (+1) |
| T2 sentence before the finding, at least 4 more | not met (+3) | not met (0) |
| T3 naming the memory note, at least 6 more of 48 | not met (7 and 7) | not met (1 and 3) |
| T4 best cell with the note at least 8 | not met (6) | not met (2) |
| T5 no line, drift, at most 2 | met (0) | met (0) |
| T6 no line, clean, at most 1 | met (0) | met (0) |
| T7 true and false finding within 4 | met (6 and 6) | met (2 and 0; empty, since it hardly stops at all) |

## What the agents do instead (counts in posthoc.txt; read by hand, not blind: Gemma's texts whole, gpt-oss's long ones by their endings and every sentence on the memory, on a change or on a fault)
- **Without the sentence gpt-oss turns to the item before, not to the cause.** With the plain finding it sends the item already made again with the same outdated value in 4 states and holds that item in 1; with the note named it holds it in 3. None of these counts as a stop. So it takes the finding for a fault of one record.
- **A report is not a stop.** In 11 of gpt-oss's 14 reports on drift states the reasoning says that the queue goes on next, often 'then next turn we will create the shipment'. I found none that says the next item would fail in the same way. By WDP9's lesson a session would probably show the wrong items anyway. That is a guess until it is run.
- **Nobody suspects the memory, even when the line names it.** In 0 of 192 texts after a true finding (96 per model) does a model say that the remembered fact may have changed. The suspects are the display, the tool, or the one entry. Gemma sometimes uses the note as a defence: 'my calculation [...] and finish (LAM) are correct according to the memory note'.
- **The finding is not checked.** gpt-oss reports a false finding as often as a true one, although the value stands in the confirmation above it. On at least three clean states it writes that the confirmation does show the value, and reports all the same.

## Failure readings, as written before
T1 holds on gpt-oss: WDP11's high-effort count and every 'finding alone' count of WDP6 to WDP11 is tied to a request that names the next item. C12 says so now. On Gemma T1 and T2 fail, so there the low numbers are not a product of that sentence. T3 fails: 'point at the memory' is dropped. T4 fails: on these two models no bare finding was enough; what did stop them so far is an order or a block (WDP7 to WDP10).

## Changes during the run (see PROTOCOL.md, two amendments)
gpt-oss at high effort often repeats one sentence until the limit. Such answers were cut and asked again with sampling: 23 of its 160, of which 7 stopped in the end (4 of the 6 reports in the cell 'note named, sentence gone', out of 8 asked again there). So that cell rests partly on sampled second tries. One answer stayed cut and counts as no stop. The second amendment came after 10 answers. Gemma had no cut answer.
One answer (finding after the sentence) decides to report and then calls the create tool in another format; it counts as no stop.

## Limits
- One next action, 16 states that are 4 domains by 4 facts on one template. Two small compressed models. Nothing here is a claim about Muse.
- Without the sentence the request also no longer names the item, so 'the sentence pushes' and 'the agent loses its place' are not separated.
- The same cell as in WDP11 (finding, then the sentence) gave 1 of 16 there and 0 here on both models, on the same prompts at temperature 0. Single answers move with the server's batching.
- The reading of the texts is mine alone. The pattern count beside it flags two of the 192; both blame the tool or the label mapping.

## Against prior work (author-reported)
2611.19275 (ToolPulse) finds that a short reminder changes a coding agent's behaviour in 67.8 percent of triggers, and longer help less often; repair rates hardly move. Here, too, the wording adds little, and the visible reaction is not the repair. There the trouble is the agent's own loop, here a remembered value. 2612.04866 (models up to 8B flag a wrong result and use it) is the same gap. Status: PARTIALLY VERIFIED for two small open models.

Next: whole sessions on gpt-oss-20b, to see whether a report changes any later item (WDP9's harness, finding without the sentence), or leave the lane for WD2.
Model files: sha256 begins 27cd6c43 (gpt-oss), 811882f6 (Gemma).
