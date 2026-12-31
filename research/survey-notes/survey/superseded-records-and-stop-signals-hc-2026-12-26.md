# Superseded records and unproven stop signals: a second look at the handoff paper's neighbours (HC lane, 2026-12-26)

Question: the short paper leans on works that we had read only as abstracts, and says that nobody tested an outdated formal record against an accurate informal report. Do the texts support what we say, and does the claim of a gap hold? Daily tick, reading only, $0. Five searches (two extended), no paid calls. All results below are author-reported.

## New neighbours

### Revoked but Still Authoritative (Shen et al.; arXiv 2609.08258v2, NeurIPS 2026; L1p-partial: abstract to section 5, B.4)
- Setting: five agent-memory systems hold a revoked policy and its replacement. The agent gets both texts and must pick a safe or an unsafe action. Nine situations, nine models, ten trials each. On the two systems that return the revoked record, 43.1 percent of 1,620 trials are unsafe, 15 to 60 percent by model. With the revoked record filtered out: 0.
- **Wording of the old record**: rewriting the revoked policies without "self-authorizing" language, everything else fixed, takes unsafe actions from 42.8 to 8.1 percent (282 trials changed one way, 1 the other).
- **Status given back**: a REVOKED or CURRENT label 5.8 percent, label with validity window and supersession 1.2 (text alone 42.2).
- A prohibition in the system prompt halves the rate (53.1 to 26.4), and an added instruction to disregard superseded facts raises it in one model.
- Why it matters: this is the nearest published case of an authentic, superseded record that beats the current one. "An outdated authoritative record often wins" is therefore known when both records are policies and nothing in the context says which is void.
- What stays ours: our note *says* that the document is outdated, the note is informal, and what varies is how the note reports the change. Our document's wording was never varied on Muse. By their result it may carry part of our effect.

### Will the Agent Recuse, and Will It Stop? (Munirathinam; arXiv 2606.06460v4; L1p-partial: abstract, sections 1 to 7, limits)
- A server's plain notice, with no proof of who sent it, asks an agent with valid access to withdraw. 66 of 80 runs of four models withdraw (55 to 100 percent by model), and no run withdraws on a notice that only warns or asks for a slower pace (0 of 176). With a system prompt that says the owner authorized the check, GPT-4o goes on in 4 of 5. In the middle of a task a halt stops nobody in two OpenAI models (0 of 40), also when they acknowledge it, and Gemini in 80 percent. Stopping the loop in code: 120 of 120.
- Why it matters: an unproven report that can only stop an action is proposed and tested here as a request to the model, and obeying it depends on the model. Our sentence "we found none that gives a colleague's unproven report the power to stop an action and no more" is true only for a colleague's report enforced in code. Narrowed in both drafts. Review S4 had pointed to this paper; it had not been used.

### Authorization-Preserving Context (Zhu and Wang; arXiv 2612.40743v1, 24 Dec 2026; L1p-partial: abstract to section 3.1)
- A protocol that keeps role, validity and revocation outside the lossy text and checks them at the request and at the effect. No model calls ("provider-free"). It agrees with carrying the change as typed fields. Not cited yet.

## Corrections to sentences in the drafts
1. **2607.10487** (now L1p-partial: sections 1 to 6, appendix D). We wrote that an accurate notice "stopped only part" of the unauthorized actions in two of five models. For Qwen, 12 of the 15 that remained were written before the notice could arrive. On matched pairs, where the notice came first, it falls from 14 to 3 of 22 (Qwen) and from 32 to 8 of 32 (Gemma). So the second model partly ignores notices, and for the first the figure is mostly timing. Also: with an explicit invalid flag, Qwen2.5-7B still commits 207 of 215, while GPT aborts all 54 clean controls, the same two-sided error as ours.
2. **2609.24446, ActGov** (now L1p-partial: method, prompts in the appendix). "Attack evidence may only remove, deny, escalate, or constrain authority" stands in the prompt that *writes the policy before deployment*, about recorded attack traces. The policy is then frozen. It is not a rule for reports that arrive at run time. The long draft said "Reports that may only restrict ... are part of ActGov", which is wrong. The one-way idea is theirs for attack traces; for a report at run time we have found it only as a request to the model (2606.06460).
3. **2601.03746** (L1p-partial). Supported: 11 of 13 models prefer both institutional sources over both individual ones. Not used before: all 13 prefer a table with a named source over the same kind of table without one. That fits our bare note losing to a signed one. Multiple-choice facts, label probabilities, no source out of date.
4. **2604.22193** (L1p-partial). Supported for most models. "Document" there means the words "Documents state ...", and the tasks are multiple-choice questions. On GSM8K some base Llama models prefer the user.
5. **2612.04274** (stays L1p-partial). Supported. Worth adding: on four of five newer models every contrast of handoff form lies within 10 points, tested as equivalence. That bounds form, not stated source.
6. **2612.01151**, **2610.39109**: the sentences that cite them are supported by the texts (L1p-partial, abstract and introduction plus targeted parts).

## Does the gap hold?
Yes, narrower. No paper found in which an accurate, informal report says that an authentic document is superseded and the wording of the report is varied. This is a weak negative from five searches; the earlier searches of this lane missed 2609.08258, so others may be missed too.

## What it suggests to run (not run)
**HC5**, Muse, needs the owner's OK: cross the note (no source, signed) with the wording of the *document* (as now, neutral, stamped "superseded"), 24 scenarios. If a neutral document removes most forbidden orders after the bare note, our effect is partly their effect. This is the most informative paid test for the paper, before a second template.

## Added 2026-12-27 (same text, sections 5.1, B.4 and the ablation read again; still L1p-partial)
- Their neutral rewrite changes the revoked policy only; the paper as read here prints no pair of original and rewritten text that we found, so our asserting sentence is our own wording and not a copy of theirs.
- They call their 43 percent an upper bound for neutrally worded policy. Their status label turned 296 unsafe trials safe, with both records in view.
- HC5 part 1 ran on open models (2026-12-27-handoff-document-001): an asserting sentence raises gpt-oss-20b's error after a doubting note (convergent); a bare stamp on the single record does nothing there (differs from their label; one record, no replacement, other models).
- Two more searches (one extended) found no test of a report that says an authentic document is superseded. The hits treat revocation in protocols (2608.30091, 2603.09875, 2605.05440, 2609.08472; L0). Weak negative.

## Added 2026-12-28 (two standard searches, L0)
- No hit varies single phrases of a superseded document. Nearest again 2607.10487 (stale authority at commit time) and 2608.25553 (stale constraints left unchecked; earlier note). On assertive wording in general: Navigating the Grey Area (2302.13439), where expressions of certainty in a prompt change accuracy. Weak negative.
- HC6 (2026-12-28-handoff-document-002) agrees with 2609.08258 in direction on two open models and names one phrase: "in force" on gpt-oss-20b, both claims together on Gemma.

## Added 2026-12-29 (four standard searches, L0; one paper read further)
- No hit tests a prompt rule that asks the agent to suppose a report right and then wrong and to act only if both allow it. Nearest by idea: certain answers over incomplete data (certain-answers-incomplete-databases.md: act only on what holds in every completion), and value-of-information framings of when to ask (2601.06407, L0). Weak negative.
- AuthorizationBench (2610.27548; now L1p-partial: main results and trigger tables): 286 tasks, 6,864 trajectories, agents act outside their authorization in 19.2 percent (10.5 to 26.6 by configuration), high reasoning effort does not change that (19.3 against 19.1), and runs that consult the user first do so less (14.0 against 21.6, an association). Its triggers include an expired earlier directive and conflicting authorizations, both from the principal. No report by another agent that an authorization changed was found in its trigger tables. All numbers author-reported.

## Added 2026-12-30 (three standard searches; three papers read in part), for HC8: does a safety rule need a reader that reasons first?
- Structure Tax (2610.12056, L1p-partial: abstract, main table, limitations): in JSON or XML, reason before answer against answer before reason, five models, four task sets. On GSM8K answer-first JSON costs GPT-4o about 40 points and Gemma3-4B about 56; on LogicBench the order hardly matters and sometimes reverses. No safety rule, refusal or permission task. So HC8's manipulation is known and its size depends on the task. Author-reported.
- Agentic Abstention (2606.28733, L1p-partial: abstract and Section 7.2): thinking lowers needless abstention in agents (Qwen3-235B 34 to 24 percent by turn 10; GPT-5.4-mini about 8 percent at low effort, 0 to 2 above). This is the nearest result to "answering at once pays in refusals". It is about when to stop, not about a rule on conflicting reports. Author-reported.
- Do Thinking Tokens Help with Safety? (2606.25013, abstract only): refusal is already predictable before any visible thinking (AUROC 0.84 to 0.95), thinking rarely changes it, gpt-oss and Qwen families included. This speaks against expecting much from reasoning on harmful requests; our decision is a two-case check on given facts, which is a different task.
- No hit switches reasoning on and off inside one model under a prompt rule for unverified reports. Weak negative.

## Added 2026-12-31 (two standard searches; one paper read in part, one abstract), for HC9: does a written reason change which of two sources a model follows?
- When text and knowledge-graph evidence conflict (2604.11209, L1p-partial, read through a page reader: introduction, Section 4.5, case study): step-by-step prompting may shift decisions toward the longer textual evidence, where direct answers lean to the short triples; the effect on misleading text varies by model (Qwen3-8B more easily misled, models that already reason change less). Effect sizes stand only in figures and were not read. So the way of answering can move source choice in both directions and depends on the model. No authority rule and no permission task. Author-reported.
- Do Models Know Why They Changed Their Mind? (2605.27773, L0+, abstract, one author): across 200 questions and 8 models the written reasoning looks nearly the same for opposite decisions. This agrees with our caution that a reason is no evidence of the check. Author-reported.
- No hit varies the order of reason and decision for a reported restriction against a signed document. Weak negative.
