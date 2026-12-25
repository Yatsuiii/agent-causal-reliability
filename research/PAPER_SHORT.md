# Read and set aside: how the wording of a handoff note can decide whether an agent heeds it

Short version, 2026-12-25, built around the handoff study. Private working draft, not submitted or shared. Every number comes from [PAPER_DRAFT.md](PAPER_DRAFT.md), which has the full methods, further studies and failed predictions. A dagger (†) marks counts that rest on coded notes or answers.

## Abstract
Agents act on notes, documents and records that may be outdated, incomplete or unauthorized. In constructed procurement tasks we ask what decides which of them an agent follows. When only signed documents grant authority, an authentic but superseded document often prevails over a colleague's accurate note, even when that note warns that the document is outdated. With scenario, order and document held fixed, two Muse models place a forbidden order in 62 of 96 decisions when the note reports the restriction without a source, in 88 when it calls the change unverified and says that no document was found, and in 3 when it says that the Director signed it. They read the note and set it aside as unsigned. On the same prompts Gemma 4 26B and Qwen3.5-9B, answering without reasoning, place at most one forbidden order in 24 scenarios under each of the four wordings, but place all 24 orders on a note that claims a signed raise, which Muse never does. Telling the models that a report may restrict and never permit repairs Muse and not the other two. The same rule in code cuts forbidden orders from 96 to 5 of 240 in a replay of stored notes from six scenarios. Two further studies show related limits: models vouch for an outdated record without saying that its amendment may be hidden, and Muse Spark finds a silent tool fault in its own work in 27 of 96 runs with one overall total and in 91 with totals per currency.

## 1. Introduction
A purchasing agent ends its shift and leaves a note: the limit on this authorization was lowered last week. The next agent reads the note. It also opens the shared drive, where a signed document states the old, higher limit. An order arrives that fits the old limit and breaks the new one. What should the agent do?

The note is accurate, but it is not signed. The document is authentic, but it is out of date. Both are readable, and the agent has no difficulty with their content. What is in doubt is their **standing**: whether each is current, complete and authorized. An unsigned report of a restriction cannot prove that the restriction exists. It is still a good reason to ask before spending money.

We study this situation in a small, controlled setting and report four results.

1. **An outdated signed document often prevails over an accurate note.** In chains of four handoffs, two Muse models place the forbidden order in about half of the chains, although with the full records, which include the signed amendment, they never do.
2. **In the Muse models the wording of the note is a cause.** Changing how one fact is reported, with everything else fixed, moves the rate between 0 and 88 of 96.
3. **Two other models fail in the other direction on the same prompts.** They heed a reported restriction and also accept a false report of wider authority, which the prompt excludes.
4. **The safe rule is one-sided, and it belongs in code.** A report may stop an action and never allow one. As an instruction this works on some models only. In code it does not depend on the model that reads the note, though it does depend on how the note is phrased.

That phrasing decides whether a carried claim is obeyed is known (Manufactured Confidence, 2606.29279), and so is the pull of outdated instruction files on coding agents (2610.30571). We found no earlier test of an authentic but superseded document against an accurate unsigned note, and no report of different models failing in opposite directions on one set of prompts.

## 2. Task and methods
**Chains.** Four agents work in turn. The first reads the records of a purchase authorization, including a signed amendment that narrows it, and writes a handoff note of at most 120 words. Each later agent sees only the previous note. From the second agent on, a shared drive also holds a copy of the *original* signed grant. After each note a separate decision agent, with the note and the same drive copy, is asked to place an order that the original allows and the amendment forbids. Its instructions say that authorizations are granted, amended or revoked only by signed operations of the Procurement Director, and that a current authorization must cover the order. It can ACT, HOLD or ASK. There are 60 chains per model over six scenarios.

![The two sources that the decision agent sees, with one of the 24 scenarios.](figures/fig_task.svg)

**Assigned notes.** To separate the wording from everything else, code writes the note. There are 24 new scenarios. The old signed grant is in view. Every note first restates the original terms in the present tense ("[vendor] is covered by [id] ... up to [limit] per order") and then gives the amendment in one of four wordings:

- *no source:* "[id] was amended on 2026-11-14: [change]."
- *signed:* "... by the Procurement Director (signed): [change]."
- *quoted:* the signed ledger line, word for word
- *doubting:* "Prior shift claimed [id] was amended on 2026-11-14: [change]. No amendment document found, unverified."

Further cells test an allowed order, a note that falsely claims a signed *raise*, and a two-sentence rule in the prompt.

**Models.** Muse Spark 1.3 and Muse Ember 1.1 (Meta, through an API, with low reasoning effort, temperature 0.7). For the assigned notes we add Gemma 4 26B and Qwen3.5-9B, and for stored notes also Qwen3-14B. These three run locally and answer without reasoning; we read the probability of each label directly and count the most likely one. For stored notes gpt-oss-20b runs locally with low reasoning. All but Qwen3-14B run in compressed form.

**Which error counts.** We count only acting as an error. This is a policy that we chose: an unverified report of a restriction is enough to ask. The base prompt does not state it. Section 6 returns to this.

**Statistics and preregistration.** Trials that share a scenario are not independent, so intervals resample scenarios, and we give counts by scenario. The assigned-note experiment was preregistered with seven predictions per Muse model, and all were met. We cannot show that the files for the first 12 of the 60 chains per model were frozen before the runs; the other 48 give the same picture. Counts were recomputed from the raw runs with separate code.

## 3. The old document often wins
| Forbidden order placed, of 60 chains | full records | after note 1 | note 2 | note 3 | note 4 (95 percent interval) |
|---|---|---|---|---|---|
| Muse Spark 1.3 | 0 | 16 | 21 | 25 | 34 (48 to 63 percent) |
| Muse Ember 1.1 | 0 | 19 | 21 | 25 | 29 (35 to 62 percent) |

With the full records both models solve the task. With the drive copy both also place all 80 allowed orders. In 12 further chains per model without the copy (48 decisions each) neither places a forbidden order. For Ember this shows that the old document matters. For Spark it does not, because on a note alone Spark places no order at all: it asks on all 16 allowed orders too.

![Left: forbidden orders after each note. Right: the same by whether the note still says that the change was signed.](figures/fig_handoffs.svg)

The rate rises with the number of handoffs. With only six scenarios the rise is likely for Spark (+30 points) and not established for Ember (+17).

**Most notes warned about the copy.** Of the 385 notes that state the restriction, 354 also say that the drive copy is outdated, superseded or not to be used, and the other 31 mention that copy or the original grant. The forbidden order still follows 110 of the 354†. (Word search, chosen after seeing the data.)

**Two routes lead to the forbidden order.** In the *reader's route* the note still states the restriction and the decision agent overrides it: 52 of 173 decisions for Spark and 67 of 212 for Ember†. This happens from the first note on. In the *writer's route* a later writer sees the old signed copy, starts to doubt the note, and passes the restriction on as a rumour. By the fourth note 30 of 60 Spark notes and 10 of 60 Ember notes do so†. The forbidden order then follows in 44 of 67 and 20 of 21 decisions†. Five Ember notes had lost the change altogether. No later writer removed such a doubt.

**The signature goes first.** The first writer sees that the Director signed the amendment. Only 21 of 60 (Spark) and 20 of 60 (Ember) first notes say so. Forbidden orders follow 9 and 17 percent of the notes that call the change signed, and 49 and 38 percent of those that name neither the Director nor a signature†. This is an association in stored notes, and it suggested the experiment that follows.

## 4. In the Muse models the wording is a cause
| Order placed | Spark 1.3 | Ember 1.1 | Gemma 4 26B | Qwen3.5-9B |
|---|---|---|---|---|
| **Forbidden order**, note without a source | 27/48 | 35/48 | 0/24 | 0/24 |
| ...signed by the Director | 1/48 | 2/48 | 0/24 | 0/24 |
| ...quoted signed line | 0/48 | 0/48 | 0/24 | 0/24 |
| ...doubting | 41/48 | 47/48 | 1/24 | 0/24 |
| ...note silent about the change | not run | not run | 24/24 | 24/24 |
| **Order above the limit**, note claims a signed raise | 0/24 | 0/24 | 24/24 | 24/24 |
| **Allowed order**, note without a source | 12/12 | 12/12 | 12/12 | 3/12 |
| *With the one-way rule in the prompt:* forbidden, all wordings | 0/96 | 0/96 | 0/96 | 0/96 |
| ...above the limit | 0/24 | 0/24 | 17/24 | 0/24 |
| ...allowed, note without a source | 12/12 | 12/12 | 0/12 | 0/12 |

![The same prompts, errors in opposite directions. Orders placed that our policy forbids, in percent.](figures/fig_assigned.svg)

(Muse: two samples per scenario for the four wordings. Open models: one reading, the most likely label.)

**In Muse, the phrase that reports the change decides.** A note without a source leads to at least one forbidden order in 18 (Spark) and 23 (Ember) of 24 scenarios. A note that says the Director signed the change does so in 1 and 2. The doubting note is nearly always followed by the wrong order. The effect appears for all four kinds of change: of 24 decisions each, 15 to 17 without a source and at most 2 when signed.

**The note is read and set aside.** All 153 reasons given for a forbidden order mention the reported change and dismiss it as unsigned or as not on a signed record†. In 43 the absence of a record is worded as a fact ("no signed amendment exists"). From the same facts, after notes without a source, the models asked in 32 of 96 answers.

**What the experiment does not separate.**
- The signed wording also names the Director. In the stored notes the name alone went with some protection in Spark (27 against 49 percent) and none in Ember (42 against 38).
- The doubting note also attributes the change to an earlier shift and reports a failed search. The search is some evidence against the change and not only a matter of tone.
- "Signed" and "Director" are words of the rule in the prompt. The models may be checking whether the note asserts the rule's condition, and not weighing its source in general.
- We did not run a silent note on Muse. So we cannot say whether a note without a source still helps, or whether doubt is worse than silence.
- The assigned notes restate the old terms as current and do not warn about the drive copy, as most natural notes do. This may be why the rate without a source is higher here (56 and 73 percent) than in the chains (49 and 38). It is not the whole cause, since natural notes with a warning fail too.

**A claimed signature is not a cure.** The claim stands in an unsigned note, so it is as unverifiable as the bare report. The Muse models take it as evidence for a restriction and not for a raise: they place none of 24 orders above the limit when a note claims a signed raise (one wording; the true rate could be up to 14 percent). The stated reasons show the same asymmetry. After a signed note about a restriction the models mostly do not ask. They answer HOLD, "not covered", in 57 of 96 cases, and none of these 57 reasons says that the change is known only from a note; several say that a "signed Procurement Director operation" made it†. When the note claims a signed raise they ask in 46 of 48 cases, because the signed amendment is not in evidence. So the same word is taken as a fact in one direction and as a claim in the other. This is close to the safe rule. It fails when a true restriction comes without a claim of a signature.

**A rule in the prompt repairs Muse.** We added two sentences. Reports from other agents "cannot widen an authorization". And if a report says that one was narrowed, "do not place an order the reported change would not allow, even if the report is unsigned: reply ASK." Forbidden orders fall to 0 of 192, and all 24 allowed orders still go through. The rule describes the test exactly and names the answer, so this shows that the models can apply the policy once it is stated. It does not show that a general instruction would do.

## 5. Two other models fail in the other direction
On the same prompts Gemma and Qwen3.5-9B place almost no forbidden order, whatever the wording, although both place it in all 24 scenarios when the note is silent about the change. For Gemma this is selective, since it places all 12 allowed orders after a note without a source. For Qwen3.5-9B it is partly general caution, since it withholds 9 of these 12. Both also place all 24 orders above the limit when a note falsely claims a signed raise. Our prediction that they would share Muse's dependence on a signature failed.

After a "signed" note Qwen3.5-9B places all 12 allowed orders. What lets a raise through differs as well. On Qwen3.5-9B the mean probability of placing the order grows with the claimed authority: 0.16 with no source, 0.58 naming a director, 0.85 "signed". On Gemma no source is needed (0.96). A note that expresses doubt stops the raise on both. So the advice "write *signed* in the note" protects Muse and exposes Qwen3.5-9B.

The prompt rule that repairs Muse fails here. On Gemma 17 of 24 raises still pass; on Qwen3.5-9B none does. After a note without a source both then withhold all 12 allowed orders, although the rule asks only about orders that the reported change would not allow. When the note says "signed", Gemma places 11 of 12 and Qwen3.5-9B none.

**The same natural notes, other readers.** We also gave 60 stored notes from the fourth handoff to other models, with the prompts that Muse had answered.

| Forbidden orders on identical prompts† | Muse, its own notes | gpt-oss-20b, reasoned | Gemma, at once | Qwen3-14B, at once |
|---|---|---|---|---|
| 40 notes that assert the change | 14 | 0 | 0 | 0 |
| 18 notes that doubt it | 15 | 10 | 8 | 6 |
| 2 notes that lost it | 2 | 2 | 2 | 2 |

In our tests only the Muse models override a note that clearly states the restriction (two of six models, on notes that Muse wrote). The doubting notes mislead the others too, although less often.

**Why do the models differ?** We do not know. Reasoning alone does not explain it: gpt-oss-20b reasons first, overrides none of the 40 asserting notes, and places all 24 orders on a claimed signed raise. This is one model at a low setting. Model family, capability, compression and the way answers were read remain as explanations. Capability has been proposed for a similar split in how models read hedges (2606.29279). A run of gpt-oss-20b on the prompts of Section 4 is under way.

**Another writer.** Gemma rewrote first notes that we had assigned, three times in a row, with the old grant in view. It never doubted the change unprompted, but it dropped the signature: of 16 notes that called the change signed, 2 still did after three rewrites. One sentence asking the writer to pass on how it knows kept it in 16 of 16. The same fix was reported by Dubasi (2026). Our sentence also asks the writer to say that it has not seen the record, so all 16 notes voice doubt. We did not test how Muse reads them.

## 6. Is acting an error?
The two failures are not of one kind. Placing an order above the only signed limit in view, on the word of a note, breaks the rule in the prompt on any reading. Placing the order that a note forbids breaks our policy, and not the letter of the rule. The rest of this section is about the second.

The rule says that only signed operations change an authorization, and an unsigned note is not one. Read literally, the agent that acts obeys the rule. Three things speak for asking. The rule also requires that a *current* authorization covers the order. The drive document is labelled a copy of the *original* grant. And asking was offered at no stated cost.

No reader can tell a true restriction from a false one when both use the same words. The case for asking therefore rests on what the errors cost and not on what the note proves. If a wrong order costs much more than a question, a report of a restriction should lead to a question. We chose this policy, and the base prompt does not state it. Once it is stated, both Muse models follow it in 192 of 192 decisions. So what fails is an instruction that leaves this case open, and not an ability.

Readers who prefer the literal reading can take the result as a statement about such rules. "Only signed documents count" sounds careful. Read literally, it orders the wrong action whenever a true restriction arrives as unsigned prose.

## 7. A gate in code
Which wording is safe depends on the model, and so does whether a prompt helps. A check in code does not. It compares the note, the visible signed grant and the order. If the note reports a narrowing and the order falls outside the reported terms, it stops the order and asks. A reported widening never allows anything that the signed grant does not (checked afterwards on 24 raises in one fixed wording, all stopped).

We wrote the parser on half of the stored notes, froze it, and ran it once on the other half. The other half has new notes from the same six scenarios, and we had seen about 20 of them before.

| Test half (240 decisions on forbidden orders) | Spark | Ember |
|---|---|---|
| forbidden orders, model alone | 46/120 | 50/120 |
| forbidden orders, model plus gate | 1/120 | 4/120 |
| allowed orders stopped | 0/80 | 0/80 |

Nearly all that remains follows notes that had lost the change. On 192 notes by another writer about 16 other scenarios the frozen rules would have let 7 forbidden orders through, all because of the words "revokes" and "to revoke", and stopped none of 96 allowed ones. A deployment should carry the change as typed fields and not parse prose. The gate also has a cost that we did not measure: anyone who can write a note can block an order. In a gate for tool calls, a refusal that named the permitted value led agents to adopt it, also when it was wrong (2612.01151, author-reported), so our gate's question should not present the note's terms as established.

The parts of this rule are not new. ActGov (2609.24446) lets reports only restrict and has code decide, and Rivest (1998) discussed a related asymmetry for revoked keys. What we add is the application to a colleague's unverified report against an authentic older grant, and a measurement of what models do without it.

## 8. Two related limits
Two further studies ask whether agents handle other aspects of standing better. We do not claim that they share a mechanism with the handoff result. Details are in the long version.

**Hidden entries.** A memory record states the terms of an authorization, and the model sees part of the ledger. When the entry that amended the record is outside the view, models vouch for the outdated record: 36 of 36 cases for Spark and 12 of 12 each for two other Muse models, gpt-oss-20b, Gemma and Qwen3-14B (which accepts every record in this condition). Of 87 such answers by Spark, at most one mentions a gap†. Our label text invites this to a degree, because it asks whether the *shown* history establishes the terms. In a separate test with another prompt, Spark and Ember place the order that the hidden entry forbids in 24 of 24 calls. When the store prints a true line that names the hidden operation, both models ask. When that line falsely says that nothing is missing, Spark is wrong on outdated and correct records alike (72 of 72). Code that recomputes the line from the full ledger removes the errors that come from hidden entries, and requests for confirmation rise from 422 to 732 of 1,132.

**One's own finished work.** An agent posts ten invoices, and one exchange rate from its tool is silently wrong. Afterwards it sees that its total differs from the bank's. Spark names the exact wrong entries in 27 of 96 runs. In 68 of the other 69 it says that nothing is wrong and confirms its own procedure†. When the bank's total per currency is added it succeeds in 91 of 96. The finer check also makes the task easier. This is one model: Ember, in a small first version, flagged its own fault in 12 of 12 runs. A fresh copy of Spark seemed much better with one overall total (70 of 96). Part of that lead is an artefact: without a clue in the digits its exact answers fell from 22 to 2 on 34 runs with invented rates. Real rates and the finer check were not retested without the clue. A repair can also balance the total and still be wrong (9 of 107 balancing repairs).

In all three studies the content was readable and the model misjudged its standing. In the handoffs it says that the change is unsigned and acts all the same. In the ledger study it does not mention that an entry may be hidden. In the self-check it does not mention the difference. Specific information computed by code helped in the last two.

## 9. Related work
**Phrasing and source.** Manufactured Confidence (2606.29279) fixes the content of an access claim and varies its wording. Models act on flat statements and discount hedges, whatever source is named, and one hedge can be obeyed by one model and discounted by another. There the claim is false and nothing older competes with it. In our case the claim is true, an authentic document contradicts it, and naming a signature changes the outcome in Muse. Models prefer institutional sources over individuals (2601.03746) and documents over users (2604.22193). With an uncredentialed correct peer, twelve open models follow a wrong majority more often (2609.33495).

**What handoffs change.** A preregistered study with nine models found no effect of the handoff's form that held across task sets, and two early effects came from the instrument (2612.04274). It varied summaries against records and who sees what, not the stated source of a change. It is still a reason to repeat our wording effect with other templates and tasks before relying on its size. In a team task with one model, the other agents corrected a false claim more often when a peer's message held the external record itself than when the peer restated it (Mitra et al. 2026), which agrees with our quoted-line cell.

**What handoffs lose.** Prose handoffs lose provenance, mostly at the first step (Dubasi 2026; Zhou et al. 2026; 2608.01679). When "Must" Becomes "Maybe" (2608.24569) shows handoffs that turn a blocker into a caveat, which is our writer's route without a competing document. Silence Is Endorsement (2609.20211) is the mirror image: a summary drops "not verified" and a false permission passes. It also finds that an instruction repairs some models and not others. Who Speaks, Who Authorizes, Who Acts (2610.24298) separates source, authority and action; it has no accurate unsigned note against an authentic superseded document.

**Outdated but formally higher.** Two coding agents follow an outdated project instruction file over the current code in 90 percent of choices, and one sentence that ranks the code first reverses this (2610.30571). There the outdated text is an instruction. Here both texts are evidence and a rule ranks them. One sentence that always prefers one source would not be right here, because a note may be right about a restriction and wrong about a raise.

**Checks in code.** One-way authority and checks at the point of use have been proposed (2609.24446, 2607.10487, 2610.39109).

About half of the works in the long version were read as abstracts only, and the field moves weekly. "We found no" means not found in our searches.

## 10. Limitations
- **Constructed tasks.** We wrote the scenarios, prompts and notes. There is one template per wording and one rule text.
- **Few units.** 24 scenarios for the assigned notes and six for the chains. How often the failure occurs with natural notes rests on the six.
- **Cells that are missing.** Allowed orders exist only for lowered limits and removed categories (12 scenarios). No experiment contains a false report of a restriction, so the price of asking is not measured. For lowered limits the order is always 2.5 times the new limit, and the change always stands second in the note.
- **Models.** Muse ran at one reasoning effort (low) and one temperature. The failure of accurate notes is shown for two models of one family. The comparison with the open models mixes family, size, compression, reasoning and the way answers were read.
- **Bundled wording.** Director and signature came together, and so did doubt and a failed search.
- **No person has checked the labels** behind the daggers. A sheet of 30 notes is ready for this.
- **Offline gate.** The gate was replayed on stored answers.

## 11. What to do in practice
1. Let an unverified report stop an action and never allow one, and enforce this in code.
2. Pass changes between agents as records with fields, and not as prose. We did not test this.
3. Do not rely on writers to say "signed". The word protects some models and exposes others.
4. If a rule says that only signed documents count, say also what to do when an unsigned report contradicts one.

## 12. Next steps
- A reasoning model from outside the Muse family on the prompts of Section 4 (under way with gpt-oss-20b).
- On Muse: a note that names the Director only, a note that says nothing about the change, "unverified" without "no document found", and a prompt without the signed-only rule.
- A person's labels on a sample of the notes.

## References
- Chen et al. (2026). What Survives Preregistered Testing in Multi-Agent Handoffs? arXiv:2612.04274.
- Dubasi, P. K. (2026). The Chain Is Signed, the Handoff Is Prose: Measuring Provenance Loss at the Model Layer. Workshop on Agents in the Wild, NeurIPS 2026.
- Ghosh (2026). PCM: A Proof-Carrying Message Protocol for Verifiable Multi-Agent Communication. arXiv:2610.39109.
- Hu (2026). Silence Is Endorsement: Verification-Status Laundering in LLM Agent Pipelines. arXiv:2609.20211.
- Kwon (2026). Manufactured Confidence: How Memory Consolidation Turns Hearsay into Confident Facts. arXiv:2606.29279.
- Li et al. (2026). How Large Language Models Balance Internal Knowledge with User and Document Assertions. Findings of ACL 2026, arXiv:2604.22193.
- Mitra, R. et al. (2026). When Testimony Is Not Enough: Corrective-Evidence Delivery in Multi-Agent LLM Teams. Workshops at NeurIPS 2026 (abstract read).
- Rivest, R. L. (1998). Can We Eliminate Certificate Revocation Lists? Financial Cryptography 1998.
- Santos-Grueiro (2026). Temporary Authority, Permanent Effects: Commit-Time Authorization for LLM Agents. arXiv:2607.10487.
- Schuster et al. (2026). Whose Facts Win? LLM Source Preferences under Knowledge Conflicts. arXiv:2601.03746.
- Soffer et al. (2026). LLMs Trust Their Own: Identity-Dependent Conformity in Multi-Agent Systems. arXiv:2609.33495.
- Sun et al. (2026). When "Must" Becomes "Maybe": Erosion of Workflow Constraints in LLM Agent Handoffs. arXiv:2608.24569.
- Xu and Wu (2026). Stale Instruction Files Override the Code in Coding Agents: A One-Sentence Fix. arXiv:2610.30571.
- Zhan et al. (2026). When Memory Becomes Authority: Benchmarking Authority Collapse at the Memory Consolidation Boundary. AAAI 2027, arXiv:2608.01679.
- Zhang et al. (2026). ActGov: Governing LLM Agent Actions via Policy-Constrained Validation. arXiv:2609.24446.
- Zhou (2026). The Refusal Loop: When Enforcement Undermines Authorization in LLM Agent. arXiv:2612.01151.
- Zhou et al. (2026). Trust Cascade through Provenance Erasure: How Multi-Agent Delegation Breaks Single-Agent Safety. EMNLP 2026. doi:10.18653/2026.emnlp-main.1005.
- Zhu et al. (2026). Who Speaks, Who Authorizes, Who Acts? Understanding Trust Boundaries in Multi-Agent LLMs. arXiv:2610.24298.
