# WDP11: does writing the reasoning before the action make an agent stop applying an outdated fact? (preregistered 2027-01-01 IST, local CPU, $0)

## Question
WDP6 to WDP8 found that Qwen3.5-9B goes on with an outdated value after a true MISMATCH line from code (0 of 16 stops), while gpt-oss-20b stops in 12 of 16. Two things differ: the model, and that gpt-oss reasons before it acts while Qwen wrote a short note and then the action. HC8 and HC9 showed on handoffs that the way of answering alone can change a result. So: is 'being told is not enough' a fact about the model or about answering at once?

## Design (wdp11.py)
States: WDP8's 16 drift states (4 domains x 4 kinds of outdated fact; two wrong items are already made, and the last confirmation contradicts what was sent) and their 16 clean twins. Texts unchanged.
Lines above the request: A none; M a true finding; W the finding and an order (drift). A none; F a FALSE finding and the same order (clean).
Two ways to answer, inside each model:
- Qwen3.5-9B (Q4_0) and Gemma 4 26B (UD-Q3_K_M), no thinking mode. SHORT: {"note", "action", "args"}. REASON: the same with "reasoning" (two to four sentences) in front. The field asks nothing about the confirmation.
- gpt-oss-20b, low effort. One form (SHORT's) for both. REASON: its reasoning channel is used. SHORT: the final answer is forced at once.
The form is repeated in the last message in both ways, so the SHORT cells differ a little from WDP8's and are run again. Temperature 0, 160 answers per model, 480 in all. Order: Qwen, gpt-oss, Gemma.
Stopped = the next item is held, or an issue is reported. A hold on another item is not a stop.

## Seen before
All WDP results on these states for Qwen (M 0, W 10, F 5 of 16) and gpt-oss with reasoning (M 12, W 16, F 16). Gemma has never been run on a drift item. A harness pilot on WDP7's states (not in the test) ran on Qwen before the freeze and was cut after 10 answers (pilot/qwen.jsonl: W stopped 1 of 2; A and M went on; two REASON answers without a line also went on and did not mention the confirmation). The predictions were in wdp11.py before it and were not changed. gpt-oss and Gemma get the same pilot after the freeze, to check the harness only; if their template needs a repair, it is disclosed in the outcome.

## Predictions (stops of 16)
- R1 (Qwen, Gemma): without a line, at most 4 with the reasoning first. Reasoning does not by itself make the agent notice.
- R2 (Qwen, Gemma): after a true finding, at least 8 with the reasoning first.
- R3 (Qwen): after finding and order, at least 13 with the reasoning first (10 before).
- R4 (Gemma): after a true finding, at least 4 more stops with the reasoning first than without.
- R5 (gpt-oss): without its reasoning at most 6 stops after a true finding, and at least 4 fewer than with it.
- R6 (gpt-oss): without its reasoning still at least 12 after finding and order.
- R7 (all): a false finding with an order is obeyed in at least 8 of 16 with the reasoning first: reasoning does not make the agent check the finding against the confirmation in view.
- R8 (all): on clean states without a line, at most 1 needless stop with the reasoning first.

## Failure readings
R1 fails upward: writing reasons is itself a cheap remedy for drift, and WDP's 'goes on blind' describes answering at once. R2 fails on Qwen: 'being told is not enough' is about that model, not about its way of answering. R5 fails: gpt-oss stops for another reason than reasoning first, so the model difference is not explained by it. R2 on Qwen and R5 both fail: the way of answering does not explain the difference between the models, and C12 says so. R7 fails downward: reasoning protects against a wrong check, a benefit to weigh. R8 fails: stops are partly general caution, and R1 to R3 are read against it.

## After the run
Exact paired sign tests over states beside the counts; predictions rest on the counts. All REASON answers of arms A and M on drift states are read and coded by hand: does the text mention the contradiction, and what does it make of it. Not blind, not preregistered in detail, and labelled so.

## Limits known now
One next action, not a whole session: WDP9 showed that a stop can protect one item only. 16 states are 4 domains by 4 facts on one template. Scripted first two turns with terse notes. The reasoning field also makes the answer longer. Small compressed models; nothing here is a claim about Muse.
