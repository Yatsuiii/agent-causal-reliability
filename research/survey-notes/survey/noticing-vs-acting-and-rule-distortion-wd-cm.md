# Noticing without acting (WD), and rules that survive but change (CM) (2026-12-25 overnight batch, reading only, $0)
Purpose: what already exists for the two lanes before anything is claimed from WD2, WDP, WDI, CM3, CMT and CMR. All numbers are author-reported. "L1p-partial" here means the arXiv full text was fetched and the abstract, introduction and the passages on the point below were read locally.

## WD (C12): the agent sees a problem and goes on

### STOCKTAKE (2607.13618, L1p-partial): the closest design to WDP
- A 26-week restocking task with six hidden factors. Each week's written rationale is graded for whether it names the failing factor; a Bayes-filter policy on the same observations is the reference.
- Four frontier models name 84 to 88 percent of hidden failures, mostly within a week. Where stress persists, 34 to 43 percent of correctly diagnosed weeks still end in a stockout. Two of the four score below a rule that ignores symptoms: they react, at too high a price.
- For us: 'detection is not the bottleneck, the step to action is' is published for frontier models. A small-model WDP result in that direction is a replication in another setting. Their paper also warns that reacting too much is the other half; our controls and the cost of a hold cover only a little of that.

### SilentGuard (2611.20595, L1p-partial)
- Agents report tool results that they flagged themselves in 77.4 percent of the runs a judge marked as flagged. Telling them that they may abstain takes wrong answers from 70.1 to 18.2 percent; enforcement in the harness from 74.0 to 1.7.
- For us: a permitted way to stop is known to help a lot. WD2's hold arm is therefore a check, not a finding.

### When Tools Fail, Agents Fabricate (2611.28341, L1p-partial)
- Failures that return partial data without an error lead to made-up answers in 38.3 percent; an honesty prompt does not help on partial data; removing visible reasoning makes it worse.

### AgentAbstain (2607.10059) and Agentic Abstention (2606.28733), both L1p-partial
- Paired act and abstain tasks: the best system gets 59.5 percent of pairs right. Over 13 systems, abstaining in time stays under 40 percent recall; one added procedure lifts one model from 26.7 to 57.4.

### Tool necessity (2605.14038, L0+), Detecting Is Not Resolving (2605.27157, L0+, read 2026-12-24)
- The first finds the need for a tool and the call itself both decodable from hidden states, with the mismatch at the step between them. The second finds the same split between monitoring and control in retrieval.

### Memory that goes out of date: StaleWorld and DCM (2611.40585), environment-probing curation (2609.11060), SafeCommit (2608.04289), all L1p-partial
- StaleWorld: agents that reuse memory after silent drift give stale answers every time; the fix is to check the premise at read time.
- Probing curation lets the memory writer query the world (read only) before it writes. With a schema change half way, pass rate 39 percent without memory, 70 with memory, 73 with probing (reward 20.0 to 22.6), so memory written from the trajectory alone already repairs most of a change that raises errors. Drift that raises no error is not isolated.
- SafeCommit certifies an action only if it is safe in every world still plausible; it is tested in a simulator without a language model agent acting.

### Doing What They Say, Not What They Reason (2606.00476v2, L1p-partial; added later the same night)
- Poker agents with a computable reference action. Once the stated conclusion is read from an explicit tag, the action contradicts it in 0.7 percent (Claude Haiku 4.5) and 1.4 percent (DeepSeek-Reasoner). The gap lies between the reasoning and the conclusion, and wrong conclusions lean to the risk-averse side.
- For us: WDP2 agrees on the first point (own stated decision and action agree 20 of 20). In our states the lean is the other way, to going on. New in WDP2 to WDP5 would be that a decision asked for as a tick inside the action is not a decision in this sense, while a sentence is. Two searches on 2026-12-25 found no test of tick against sentence for an agent's self-check (weak negative; 'Look Before You Leap' 2609.11957, 'Think Before You Act' 2610.38620 and 2604.08401 add an external or separate check, L0 or abstract only).

### What is left for us in WD
Not that agents notice and go on. Possibly: (1) which step breaks when the wrong value comes from the agent's own memory (see, tie it to the right memory line, judge, act), measured from one frozen state; (2) whether it matters that the symptom contradicts what was sent or is only an odd status; (3) what the note written after unresolved drift does to the next session. A search on 2026-12-25 found no paper on (2) or (3); that is a weak negative (about five queries).

## CM (C13): the rule is still there but says something else

### AI Guardrail Survival (2608.11392, L1p-partial): the main bound on CMT and CMR
- One compaction, one or several rules, then behaviour is replayed on the summary. A rule reduced to a residue lets the prohibited action through 34 points (Qwen) and 57 points (Llama) more often than an intact one. With several rules and a tight budget, rules lose their restricted action or are generalised to a category; generalised ones are complied against most. Some intact rules also fail. An LLM judge alone would have reversed one conclusion.
- Repeated compaction is named as the study they value most as a next step. They looked for, and did not see, a rule whose target is cut off.

### Context Codec (2605.17304, L1p-partial)
- Names the error types: omission, weakening, mutation, polarity flip ('no assets' becomes 'include assets'), scope error, and others. The evidence is constructed examples and injected errors, not natural summaries.

### Broken telephone (2502.20258, L0+)
- Repeated generation (translation, rephrasing) distorts facts step by step; temperature control and restricted prompts reduce it. Not about rules.

### Retained rules that are not followed
- I Told You Not To (2612.09551, L1p-partial): gpt-oss-120b breaks a rule that is still in context 32.8 percent of the time when it is distant and 38.1 percent when it sits in AGENTS.md, against 1.7 percent just before the task; 49.4 and 84.4 after one and two compactions.
- Omission constraints decay (2604.20911, L1p-partial): over 12 models, 'do not' rules fall from 73 to 33 percent compliance between turns 5 and 16 while 'always do' rules hold at 100 (one model quoted; one model is immune). All rules are formatting rules. Re-stating them restores compliance.
- Compaction-friendly benchmarks (2610.31778, L1p-partial): the first compaction drops about a third of anti-cheating rules; in real coding chats, process instructions and exclusions are dropped about six times as often as specifications.

### What is left for us in CM
That kept text is not a kept rule is known after one compaction. CMT adds, at small n and post hoc, that over three compactions rules can turn into their opposite without anything being injected, and how: several rules are folded under one 'No ...', and the next compaction splits the list. Searches on 2026-12-25 found no report of natural inversion under repeated compaction (weak negative, three queries). A testable follow-up is whether writing each rule as its own sentence with its own 'do not' prevents it at the same word budget.
