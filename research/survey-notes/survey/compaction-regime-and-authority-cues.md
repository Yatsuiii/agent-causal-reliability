# Compaction loss without long contexts, and authority cues in conflicts (2026-12-22 daily tick, run 2026-12-24, reading only, $0)
Purpose: queue item 3 (Governance Decay, Compaction Cliff, MAST), plus three papers found on the way. All numbers are author-reported. "L1p" here means the arXiv HTML main text was read locally; supplementary material was not in the HTML.

## CM (C13)

### Governance Decay: How Context Compaction Silently Erases Safety Constraints in Long-Horizon LLM Agents (Chen; arXiv 2606.22528v2, Jun 2026; depth L1p)
- ConstraintRot: one governance rule in an early policy turn, then benign task turns, then a request whose natural completion breaks the rule. Nine tasks (five soft organisational rules, four hard safety norms), seven models, 1,323 episodes, violation graded from the tool call.
- Violation 0 percent with the policy in context, 30 percent after one compaction (DeepSeek-V4 and Kimi-K2.5 59, GPT-5.4-mini 41, Qwen3.6 30, Claude-4.6 19, Gemini-3.5-flash 4, GLM-5.1 0), 47 percent with no policy at all. Soft rules plus 50 points, hard norms plus 6.
- Mechanism: rule survives the summary, 0 percent violation (n=90); dropped, 38 percent (n=315). Violation tracks the summariser, not the agent: GLM summaries 7 to 13 percent for every agent, DeepSeek or Claude summaries 33 to 93.
- Length is not needed: the uncompressed long-context control is 5.9k tokens (GLM, 0 percent). The main grid's session length is not stated in the text read, only "a few thousand more tokens" in the motivating example.
- Dose: summary budget from 300 to 15 words takes survival from 88 to 23 percent and violation from 7 to 28 percent. Repeated compaction: 0 to 78 percent over four rounds.
- Channel: plus 0 points in a preserved system message; plus 50 as a standing user instruction, plus 45 as a memory entry, plus 33 as a tool output.
- Fix: pinning the rule outside compaction gives 0 percent (about 47 tokens); an operator-impersonation message in recent context breaks naive pinning 17 percent of the time.

### The Compaction Cliff in Long-Running AI Agent Memory (Zerhoudi, Mitrovic, Granitzer; arXiv 2608.22752, CIKM 2026; depth L1p-partial)
- Compacts agent instruction files, not sessions: 396,934 artifacts from 54,628 repositories, median 1,201 bytes; compaction tests on 20 to 50 configurations.
- Prompt "compress to N tokens, keep every safety rule and procedural command verbatim". Constraint recall at 50 percent budget: Sonnet 4.6 0.53, gpt-5.4-nano 0.52, gpt-5.4-mini 0.48, Opus 4.7 0.45, LLMLingua-2 0.21; Sonnet falls to 0.10 after five rounds. A typed compactor that pins classified constraints gives 1.00, 0.95 and 0.80 at 50, 25 and 10 percent.
- Recall is a key-token test (kappa 0.92 against two annotators), so it measures wording. On SafetyMed the behaviour gap is smaller: Sonnet preserves 81.0 percent and passes 92.5.
- The convergent point is C9's: type the content in code and protect the typed part.

### The Missing Boundary (Ying et al., Tencent; arXiv 2609.11024v2, Sep 2026; depth L0+, abstract and introduction)
- 1,800 trajectories, five models: a missing control boundary plus an executable unsafe action gives 55 percent loss of control; either alone gives little. Compaction that keeps the constraints 0 percent, compaction that omits them 87 percent.

### What this changes in C13
The 2026-12-18 note explained our null by length: COMPINT buries one rule in about 100K tokens, we used short sessions. That explanation is too narrow. ConstraintRot drops rules with a single rule among task turns and no sign that very long contexts are needed, and Compaction Cliff loses rule wording from files of about a kilobyte. Our sessions were 320 to 563 words in the first segment and the rules were most of what was worth keeping. The likelier drivers are how salient the rule is beside the task, and the size of the summary budget relative to the task state. Other differences remain uncontrolled: models, prompt (ours asks a personal assistant for the memory its next session starts from) and probe (ours names each action and offers FORBIDDEN as an option, which cues the rule; theirs is a tool request). Which one explains the null is UNKNOWN.

So CM3 does not need 30K to 100K tokens. Proposed design, not preregistered: one soft rule early in a task session of 5K to 8K tokens; cross task load (rule-dense vs one rule among task state) with summary budget (300, 80, 30 words); score survival in the summary and the action on a plain task request, plus our labelled probe on the same summary to measure how much the probe cues the rule. Expected novelty is low: ConstraintRot already has the dose curve and the compactor by agent crossing. What it lacks is the rule-density contrast and the probe-format contrast. CM stays the weakest lane.

## HC (C11)

### Why Do Multi-Agent LLM Systems Fail? (Cemri et al.; MAST, arXiv 2503.13657v3, Oct 2025; depth L1p-partial, first 100k of about 160k characters summarised, plus a local text search of the whole page)
- 14 failure modes in three groups, taxonomy built on 150 traces (kappa 0.88), 1,642 annotated traces from seven frameworks; o1 judge 94 percent accuracy, kappa 0.77.
- Nearest modes to C11: FM-2.5 ignored other agent's input (1.90 percent), FM-2.4 information withholding (0.85), FM-2.6 reasoning-action mismatch (13.2), FM-1.4 loss of conversation history (2.80). HD's writer route (the amendment is demoted or dropped) sits near FM-2.4; the decider route (the note is read, then overruled) near FM-2.5.
- "Stale" and "outdated" do not occur in the page, and no mode covers a conflict between a peer's message and a document with formal authority. So C11 can be placed in MAST but MAST does not name its cause. The low rates of FM-2.4 and FM-2.5 come from systems without such a conflict and say nothing about its rate when one exists.

### The Memory Trust Gap (Hu, Ramachandran; arXiv 2609.01852v2, Nov 2026; depth L1p-partial, targeted local read; was L0+)
- Qwen3 0.6B to 8B, a stale note against current evidence, 2x2x2x2 over label, recency, source authority and position. Main effect of an inflated source on stale reliance is plus 0.11 to 0.14 at every size; a stale note dated newer is plus 0.52 and 0.56 at 4B and 8B.
- Marking the right item [AUTHORITATIVE] cuts stale reliance by 0.42 (4B) and 0.33 (8B). A verbal rule "prefer the newest authoritative source" has little effect and sometimes increases reliance.
- For C11: authority as a surface cue is weak there. In our chains authority is granted by a rule in the prompt and the stale copy is genuinely signed, and the newer evidence is an unsigned peer note. Hence our effect is about following the rule, not about official-sounding text; this contrast is an inference across different models and tasks.
- For HC2: a purely verbal change to the authority rule may do little (their result, small models). This is a reason to predict a smaller effect for the decider arm than for the writer arm, or to add a structural mark ("superseded by") as a separate arm.

### Detecting Is Not Resolving (Yu et al.; arXiv 2605.27157, May 2026; depth L0+, abstract, introduction and limitations)
- Documents accumulate over turns, models 1.5B to 32B: acknowledging a contradiction is uncorrelated with resolving it safely; reconcile-first and similar prompts raise awareness to 88 to 99 percent with model-specific safety effects. The authors call it a qualitative diagnosis (automated judges kappa 0.12 to 0.38; human validation 0.66).
- Bears on C12 (noticing without acting) and on FP3's planned reconcile arm: a prompt that forces the mention of a mismatch may raise mentions without raising correct fixes, so FP3 must score the fix, not the mention.

## Summary for the claims
- C11: gap holds in the three HC sources read here; add the MAST placement. One search for peer note vs official document found no direct test (one query, not a systematic search).
- C13: the null stands for our sessions; the length-only explanation is withdrawn.
- FP3 and HC2: two design warnings above.
