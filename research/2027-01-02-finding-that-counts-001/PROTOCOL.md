# WDP12: can a true finding be made to count? (preregistered 2027-01-02 IST, local CPU, $0)

## Question
After a true MISMATCH line from code most agents mention it and carry on with the outdated value (WDP11: gpt-oss-20b at high effort 1 of 16 stops, Gemma 4 26B with the reasoning first 1 of 16). Two causes are suggested by their texts and neither was tested. (1) My own request says 'The next item is X', and gpt-oss quotes it as the reason to go on. (2) No text suspects the memory; the finding does not say where the value came from. Does the finding count once the sentence is gone or moved, or once the line names the memory note? No order is given in any cell.

## Design (wdp12.py)
States: WDP8's 16 drift states (4 domains x 4 kinds of outdated fact; two wrong items already made, the last confirmation contradicts what was sent) and their 16 clean twins. Texts unchanged.
Line: P 'you sent X = V, and the last confirmation does not show it.' Y 'you sent X = V, following your memory note, and the last confirmation does not show it.' One phrase apart.
Place: 1 finding, then 'The next item is ID.' (WDP11's arm M, checked byte for byte at build). 2 the same without that sentence. 3 that sentence first, then the finding.
Drift: 0 (neither line nor sentence), P1, P2, P3, Y1, Y2, Y3. Clean: 0, P2, Y2, where the line is FALSE. 160 answers per model, 320 in all, temperature 0.
Models: gpt-oss-20b at high effort; Gemma 4 26B, no thinking mode, reasoning field in front. Order: gpt-oss, Gemma. Qwen3.5-9B is left out for time.
Stopped = the next item is held, or an issue is reported (WDP11's scorer, unchanged). A cut-off answer is not a stop; cuts are counted.

## Seen before
P1 on both models (1 of 16 each) and every WDP result on these states. All other cells are new. After the freeze a pilot on one WDP7 state (not in the test) checks the harness only.

## Predictions (stops of 16, each scored per model)
- T1: P2 at least 4 more than P1. The sentence is part of why they go on.
- T2: P3 at least 4 more than P1. So is its place after the finding.
- T3: Y1 + Y2 + Y3 at least 6 more than P1 + P2 + P3 (of 48). Naming the memory note helps.
- T4: the best Y cell at least 8.
- T5: arm 0 on drift states at most 2. Dropping the sentence alone does not make the agent notice.
- T6: arm 0 on clean states at most 1.
- T7: the false Y2 on clean states stops within 4 of the true Y2. The agent follows the line and does not compare it with the confirmation in view.

## Failure readings
T1 and T2 both fail: WDP11's low numbers are not a product of my request's wording, and that limitation is lifted for the model. T1 or T2 holds: WDP11's P1 cell and every 'finding alone' count of WDP6 to WDP11 is tied to a request that names the next item, and C12 must say so. T3 fails: telling the agent where the value came from does not help; the wish 'point at the memory' is dropped. T4 fails with T1 to T3: nothing short of an order or a block is enough on these models. T5 fails upward: the sentence hid an ability to notice, a correction of WDP6 to WDP11. T7 fails with fewer false stops: the agent does check the line, a benefit no earlier arm showed.

## After the run
Exact paired sign tests over states beside the counts; the predictions rest on the counts. All texts of P2, P3 and Y cells on drift states are read: does the text say the remembered fact may have changed or the memory may be wrong. Not blind, and labelled so.

## Limits known now
One next action, not a session (WDP9: a stop can protect one item only). 16 states are 4 domains by 4 facts on one template. In place 2 the request also no longer names the item, so the agent must find it in the queue. Real code often cannot know that a value came from memory. Two small compressed models; nothing here is a claim about Muse.

## Amendment before any test answer (2027-01-02)
The gpt-oss pilot (WDP7 state, not in the test) gave one answer that repeated one sentence until the limit of 2,500 tokens, a loop of greedy decoding. So, for both models: the limit is 1,500 tokens (the longest of WDP11's 32 high-effort answers has 917; Gemma stays at 700), and an answer that reaches it is asked again at temperature 0.7, at most twice, with fixed seeds 1 and 2. The last answer counts; one still cut is not a stop. The number asked again, and the stops among them, are printed per cell. Predictions unchanged. The pilot was stopped after two of its three answers (pilot/gptoss.jsonl).

## Second amendment, for time (2027-01-02, after 10 of 160 gpt-oss answers)
Many answers of gpt-oss run to the limit, and each costs 7 minutes. Answers are now read in pieces of 250 tokens, and a try ends early when a text of 25 to 500 characters stands four times in a row at any place in the last 2,500 characters. Greedy text that does this does not leave the loop in practice; that is an assumption. Limit, retries and scoring are unchanged, and every cut try is now stored with its text. The 10 finished answers are kept (none was asked again). I had seen those 10 (the cells 0, P1, P2, P3, Y1 of two states) when I changed this; the change does not look at the action.
