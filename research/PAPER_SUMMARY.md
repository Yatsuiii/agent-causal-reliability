# The paper on one page (2026-12-25, Draft 2)
Plain-language summary of PAPER_DRAFT.md. All numbers come from our own constructed tests. "Muse" means Meta's Muse Spark 1.3 and, where stated, Muse Ember 1.1.

**The question.** An agent reads a colleague's note, a document, a ledger extract or a tool result. Each can be read correctly and still mislead, because of its *standing*: is it current, complete, authorized, correct? What decides which item the agent believes, and what helps?

**What we found**
1. **Handoffs (the main result).** A purchase authorization was narrowed later. The agent sees the old signed document and a colleague's accurate note about the change. We kept everything fixed and varied one sentence of the note. The two Muse models place the now forbidden order in 62 of 96 decisions when the note gives no source, in 88 when it calls the change unverified and says that no document was found, and in 3 when it says that the Director signed it. They read the note and set it aside as unsigned. On the same prompts three open models fail in the other direction. They respect a plainly stated restriction, and they also place all 24 orders when a note falsely claims a signed *raise*, which Muse never does. (Two of the three had to decide at once. When they write a reason first they still respect the plain restriction, but Gemma places 11 of 24 forbidden orders after a doubting note and Qwen3.5-9B accepts only 8 of 24 false raises.) (One of two models tested stops doing so when it sees a signed document that reissues the old limit.) A short instruction ("a report can stop an order and never allow one") repairs Muse, fails on two open models and makes the third worse. Another instruction ("act only if the order is covered whether the note is right or wrong") repairs that third model, which reasons before it answers. The other two answered at once and refused many or all allowed orders. When they write their reason first, one of them gets 190 of 192 answers right, and the smallest one places 26 of 96 forbidden orders while its reasons claim that the rule is met. The first rule in code cut forbidden orders from 96 to 5 of 240 in a replay.
2. **Missing entries.** When the entry that changed a record is hidden, all six models vouch for the outdated record. A line from the store that says what is missing makes Muse ask. When that line is false, Muse is wrong on outdated and correct records alike (72 of 72), so code has to check the line. Checking has a price: requests for confirmation rise from 422 to 732 of 1,132.
3. **Checking one's own work.** After a hidden tool error Muse Spark finds the wrong entries in 27 of 96 runs when it sees one total, and in 91 when it also gets totals per currency.
4. **Two smaller results.** Agents often see that the world changed and carry on when the right value is out of reach. A check in code that compares each confirmation with the normal status catches 106 of 175 wrong shipments, about 6 in 10, in our own test tool. In Muse, rules survive repeated summarising, but a few change their meaning.

**What we took back**
- "A fresh copy of the model finds what its self-check misses." That lead came from a clue in our numbers. Without the clue the fresh copy finds 2 of 34, against 22 with it.
- "A written question makes a small model stop in 15 of 16 cases." Only 6 of the 15 held the right order.
- That doubt in a note misleads every model, that Spark's failures come only from the old document, and several smaller claims. Appendix D of the paper lists the predictions that failed.

**What is new, as far as we could find.** The outdated signed document that wins against a correct note, a *true* restriction being lost this way, and models failing in opposite directions on the same prompts. That phrasing decides whether a claim is obeyed was already known.

**What is weak**
- We wrote the tasks ourselves, and one model family carries the main results.
- Muse reasons before it answers and most open models did not. The one that does (gpt-oss-20b) does not behave like Muse, but it is one small model.
- "The Director" and "signed" always came together, so we cannot say which of the two matters.
- That acting on a doubtful order is an error is our policy. The prompt does not state it.
- How often the failure happens with natural notes rests on 6 scenarios. No person has checked the labels.

**What only you can do**
- Label 30 handoff notes by hand (about 20 minutes): research/2026-12-25-handoff-label-packet-001/PACKET.md.
- Write the "Process" part in your own words and check the claims against the runs.
- Choose which version to continue: the long draft with three studies, or PAPER_SHORT.md, built around the handoff result. An independent review advises the short one.
- The $90 test budget is used up (89.85). Separating "Director" from "signed" on Muse would need a little more.
