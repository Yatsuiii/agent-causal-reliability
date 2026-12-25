# The paper on one page (2026-12-25)
Plain-language summary of PAPER_DRAFT.md. Numbers are from our own tests; most models are Meta's Muse.

**The question.** An agent reads a ledger extract, a colleague's note, a document or a tool result. Each can be read correctly and still mislead, because something about its standing is wrong: a later entry is missing, the document was amended, the tool failed once. Do agents notice, and what helps?

**What we found**
1. **Missing entries.** If the entry that changed a record is not in view, models accept the outdated record: 36 of 36 for Muse, 12 of 12 for Gemma and for OpenAI's gpt-oss, 36 of 36 for Qwen. A warning does not help, not even one that describes this exact case. For Muse, a line from the store that says what is missing does help. But when that line is wrong, Muse follows it into errors in both directions (72 of 72). Gemma and Qwen are not moved by a wrong line, and Qwen even ignored a correct one when it stood above the history. Checking the line in code solves it.
2. **Checking one's own work.** After a hidden tool error, Muse finds the wrong entries in 27 of 96 cases when it sees one total, and a fresh copy of it in 70. That lead may be an artefact of our test: in 43 of the 48 runs with invented rates, only the wrong currency works back to a round number, and the fresh copy may simply notice that. What holds is the effect of a finer check: with one total per currency both nearly always succeed (91 and 95). Gemma shows no such gap. It names a wrong culprit in either role, and it approves a wrong repair 16 of 16 times once the total matches, as Qwen does. Looking the corrected value up again stops all of them.
3. **Handoffs.** In a chain of agents, an old signed document beats a colleague's correct note that it was changed. After four handoffs Muse places the forbidden order in about half the chains. Four open models (two Qwen, Gemma, OpenAI's gpt-oss) fail the other way: they believe a note that sounds sure, also one that claims more authority than was given. In the two we tested for it, doubt in the note stopped that. One of the four reasons before it answers, so reasoning does not explain the difference. One rule in code covers both: a note may stop an action and never allow one.
4. **Two smaller results.** Agents often see that the world changed and carry on. In Muse, rules survive repeated summarising, but a few come out with their meaning changed. A small open model loses about four in ten.

**What ties it together.** Agents handle content well and its standing badly. So standing should be worked out by code and attached to the content.

**What is new, as far as we could find.** How much a finer check helps a model find its own error, next to a fresh copy of it (the comparison is clean for the fine check only). The outdated signed document beating a correct note from another agent, and the reversal on other models. (Close and already known: coding agents follow an outdated CLAUDE.md over the current code.) The measured cost of checking the store's line in code. Much of the rest confirms published work, and the paper says so.

**What is weak**
- Except in the handoff study, the Muse and open-model results are not a clean comparison: Muse reasons before it answers and most open models did not.
- The handoff study has only 6 scenarios. About 20 are needed.
- We wrote the tasks ourselves, and no person has checked the labels yet.
- The fresh copy's lead in the self-check needs a test without the round-number clue. It is ready and would cost about $1.02.
- Several predictions failed. Section 9 lists them.

**What only you can do**
- Decide on the paid handoff test on Muse (about $1.73). It would show whether the wording of the note causes the failure.
- Label 30 handoff notes by hand, about 20 minutes: research/2026-12-25-handoff-label-packet-001/PACKET.md. The handoff section rests on these codes and no person has checked them.
- Check the claims against the runs and write the "Process" part in your own words.
