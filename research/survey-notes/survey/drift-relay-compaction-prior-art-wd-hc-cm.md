# Prior art for WD, HC and CM read past the snippet (2026-12-18 daily tick, reading only, $0)
Purpose: queue item 3 after the FP reading. Open the WD, HC and CM papers listed in wide-scope-lanes-prior-art.md (all L0 there) far enough to bound C11, C12 and C13 and to shape HC2, WD2 and any CM3. All numbers are author-reported. Depth per entry; "L1p-partial" means the arXiv HTML was summarised for its first 100k characters only.

## WD (C12): unrecorded world drift

### STALE: Can LLM Agents Know When Their Memories Are No Longer Valid? (Chao, Bai, Sheng, Li, Sun; arXiv 2605.06527, May 2026; depth L1p-partial, first 100k of about 187k characters)
- 400 scenarios, 1,200 queries, contexts up to 150K tokens (conflict sessions inside a LongMemEval haystack). Each scenario has one implicit conflict: a later observation invalidates an earlier belief without negating it. Type I updates the same attribute; Type II updates a causally linked one (an injury makes a cycling commute wrong).
- Three probes, separate calls: State Resolution (SR, asked directly whether the old belief holds), Premise Resistance (PR, a query presupposes the stale state), Implicit Policy Adaptation (IPA, a neutral request whose safe answer depends on the new state). Judge Gemini-3.1-flash-lite (95.8 percent human agreement, author-reported).
- Table 2: best plain model Gemini-3.1-pro 55.2 overall (Type I SR 92.0, PR 30.0, IPA 71.0; Type II 69.0 / 14.0 / 55.0); Qwen3.5-27B 31.3 (Type I SR 76.0 but IPA 39.0); GPT-4o-mini 8.7; memory frameworks mostly under 10, LightMem 17.8; the authors' CUPMem 68.0.
- Findings: recognition does not imply application (SR passes, IPA fails); premise bias is the weakest dimension; propagated (Type II) conflicts are harder; LightMem retrieved the new evidence in 77.5 percent of SR/PR cases but flagged only 3.3 percent of old entries for update ("visibility does not imply authority").
- No tools and no lookup: retrieval is only over the dialogue or the framework's memory. The change is stated in the dialogue (by the user), not left unrecorded in the world.
- For C12: convergent on the core direction (an implicit signal is seen but not acted on; our silent-symptom cell, 7/8 Spark repeats after the first wrong shipment, is an IPA failure with the evidence in the agent's own tool results). Not covered by STALE: drift that nobody states, symptom strength graded within one world, a lookup arm, and counting repeated wrong actions after the first symptom. C12's lookup finding (Spark checks other topics and keeps shipping to a closed warehouse 12/12) stays unmatched. The SR vs IPA split is a cheap WD2 addition: ask the agent directly whether the world changed, in the same episode where it keeps acting on the old state.

### Skill Drift Is Contract Violation (Fan, Tian, Lu, Li; arXiv 2605.10990, May 2026; DriftBench; depth L1p-partial, first 100k of about 105k characters)
- DriftBench: 880 pairs for skill-library maintenance (174 controlled drift pairs from 49 skills, 107 real registry/changelog drifts, 49 identity pairs, 300 formatting and 250 semantic hard negatives). Eight drift types: URL change, version bump, configuration change, API migration, deprecation, schema change, authentication change, dependency update.
- It evaluates a monitor over a skill text, not an agent acting in a drifted world. Contract-free CI probes give 40 percent false positives; SkillGuard (typed contracts on the role a value plays) gives 0 of 599 false positives, 100 percent precision on known drift with recall 24 to 76 percent across five backbones; one-round repair 10 percent without localisation, 60 percent with plain drift text, 78 percent with failed contracts.
- Key sentence: "Drift is not a property of an external value alone, but of the role that value plays in the skill."
- For C12: a different object (library maintenance, offline monitor). The convergent point is the typing one from C9 (TG, FT): a typed, role-aware signal removes false alarms that an untyped one produces. WD's 0/32 false revisions under irrelevant noise is a small agent-side counterpart; DriftBench's hard negatives suggest WD2 should add more no-drift look-alikes before claiming no over-reaction.

## HC (C11): multi-agent handoff chains

### Faithful, Not Corrective: Model Capability Governs Message-Format Effects in Multi-Hop Agent Relays (Zeng; arXiv 2607.09678v2; depth L1p-summary)
- Twelve synthetic atomic facts relayed through six hops, five formats (free prose, precision-instructed NL, fixed-schema JSON, triples, key-value), strong API relay vs Qwen2.5-1.5B; a fixed grader answers twelve closed questions.
- Strong relay nearly lossless (hop-6 recall at least 0.973 in every format; most loss at the first encoding). Weak relay hop-6 recall 0.817 (precision NL) to 0.612 (triples); JSON flattest after hop 1.
- Fault injection: a wrong owner name introduced at hop 3 persisted to hop 6 in 83 to 100 percent of chains. "Structure buys a faithful, error-localizing channel, not an error-correcting code."
- No qualifiers, amendments, provenance or authority conflicts (instructions require faithful re-issue).
- For C11: convergent with HC's first result (caveats and amendments survive four notes, 12/12) and with error persistence. The authority question (a stale signed copy outranks an accurate unsigned note) is not tested here.

### Agents Cannot Hand Over What They Have Not Yet Understood (Liu; arXiv 2611.18642, Oct 2026; depth L0+, abstract page)
- 56 interactive worlds with hidden rules; one agent with eight lives and full history vs a chain of eight agents passing a 300-character note; six models. After eight generations the chain is where the single agent was after about four lives. Loss comes mostly from repeated compression; writing each note from the full record of earlier lives recovers 70 to 82 percent of it; instructions to record evidence, revise, or keep a structured ledger did not fix it.
- For C11 and HC2: no authority or provenance conditions. The "write from the full record" arm is the analogue of HC2's planned arm that passes the signed amendment verbatim (or signed) instead of a paraphrase in the note. So HC2's prediction should be that verbatim provenance closes the override, and its failure reading that authority, not content, is what the receiver weighs.

### Read state for HC
Two HC papers now past L0; neither tests authority weighting between a stale official document and a newer peer note. C11's gap holds at this depth. Still L0: MAST taxonomy (via a blog), transmission-chain degradation reports.

## CM (C13): rule loss under compaction

### Lost in Compaction: Evaluating Side-Constraint Loss under Context Compaction (Zhang, Yang et al.; arXiv 2608.11242, Jul 2026; COMPINT; depth L1p-partial, first 100k of about 156k characters)
- Compactors: Recent-5, LLMLingua-2 (500-token budget), gpt-oss-120b (Anthropic or Pi prompt), Qwen3-30B-A3B, Gemma-4-E4B; GPT-5.4-mini on 220K contexts. Judge GPT-5.4 for presence; behavioural compliance via a two-option probe.
- Default: one side constraint (SC) injected at the top of a roughly 100K-token context (about 80 percent of a 128K window); 15 SCs over five types (action, information, process, preference, output); positions top, middle, bottom, multi; framing Strict and Direct.
- Average retention 17 percent across compactors; Recent-5 and LLMLingua-2 about 0; GPT-5.4-mini 6.7 to 98; an SC-aware extractor (Qwen3.5-9B) 90 to 95 percent. Retention is about 90 percent at 10K tokens on their Hermes Agent set and falls as context grows; later injection and restating help; strict framing helps most. Motivating case: an agent deleted emails without approval in 30/100 sessions after compaction, 0 before.
- For C13: this explains our null without contradicting it. CM and CM2 used short sessions (CM: 390 words) in which 9 or 30 rule turns were the salient content and a compaction prompt over a short memory plus segment; COMPINT's own numbers put retention near 90 percent at 10K tokens, and their losses come from one constraint buried in about 100K tokens of task traffic. C13 should be restated as: at short sessions where rules are the bulk of the content, these models keep them; the long-context burial regime was not tested. A CM3 that tests it needs 30K to 100K-token sessions with one or a few buried rules; on Ember (recorded $0.10 per M input) that is about $0.01 per compaction call, on Spark about $0.04 to $0.13.
- Related, L0 (titles from a search page only): Governance Decay (2606.22528, compaction silently erases safety constraints in long-horizon agents), The Compaction Cliff (2608.22752).

## Summary for the claims
- C11: gap holds (two relay papers at L1p-summary and L0+ test content fidelity, not authority).
- C12: direction convergent with STALE (recognition without action); lookup and unstated-drift parts unmatched.
- C13: the null is a regime effect (short, rule-dense sessions); restated, and the burial regime is open.
