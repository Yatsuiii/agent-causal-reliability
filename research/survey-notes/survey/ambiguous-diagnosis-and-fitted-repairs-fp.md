# Several culprits fit the check, and the repair is fitted to it: prior art for FP, FP5, RG and FP4 (C10), read 2026-12-25

## Summary
- **The core of our diagnosis point is textbook knowledge.** Tamhane and Mah (1985) show it for plant flow balances: with only the total balance, a gross error cannot be located, and adding finer balances fixes this. Model-based diagnosis, circuit testing and fault localisation each have their own form of it, two of them under the name "ambiguity group".
- **The core of our repair point is known in program repair.** A patch built to pass a test suite proves little by passing it. The word for it is "plausible".
- **Models that blame one step with an invented reason are known too.** The closest is One Reflex, Two Answers (Scavotto 2026).
- **What we did not find:** a language model tested on a run where code can count the culprits that fit, a second model that approves a repair fitted to that same check, and the evidence that stops it, all on one construction.
- This is a search of a few hours, not a systematic review. "Not found" means not found in what is listed here. All numbers from papers are author-reported.

Two points about our own numbers, so that the comparison is fair:
- "95 of 96" is a post hoc count on Spark's runs, with a change of at most 15 percent in the rate. On those runs Spark's self-check mostly says that nothing is wrong. Naming a culprit is what its auditor does, and it is often right, perhaps because of the clues in our items. The clean result that a model names one culprit although several fit comes from other runs with Gemma and Qwen 3.6 (FP3, FP5).
- "16 of 16" is one answer per scenario, for each of two small local models without reasoning. FP4C (controls for that test) was frozen but not yet scored when this note was written.

Our earlier notes are not repeated here: [repairs-that-satisfy-the-check-fp.md](repairs-that-satisfy-the-check-fp.md) (AccountingBench, FinBalance, 2611.33639, ClinDet-Bench, VRR-Stop, 2611.05662, 2611.40519) and [silent-tool-errors-and-self-attribution-fp.md](silent-tool-errors-and-self-attribution-fp.md) (2603.04582 and silent tool faults).

## A. When the evidence cannot name the culprit

### Tamhane and Mah, "Data Reconciliation and Gross Error Detection in Chemical Process Networks", Technometrics 27(4), 409 to 422, 1985 (depth L1p-partial: abstract and the part of section 4 on the measurement test)
- Measured flows must satisfy balance equations. A gross error is one badly wrong measurement. In their example, if the only constraint is the total mass balance, the test statistic is the same for all four streams, whatever the data. In their words, "if a gross error is present, its location is nonidentifiable unless the total mass balance constraint is augmented with additional information (such as the component balance constraints...)".
- Proposition 3 gives the exact condition: two measurements cannot be told apart if and only if their columns in the transformed balance matrix are collinear.
- **For us: this is the closest prior work to finding (a).** One total against subtotals per currency is their example with money in place of mass. We must not present "a total cannot locate the error, subtotals can" as a finding. What is ours is how a model behaves in that state. Their condition also gives a way to compute in advance which culprits a check can separate.

### Bagajewicz and Jiang, "Gross error modeling and detection in plant linear dynamic reconciliation", Computers and Chemical Engineering, 1998 (depth L0: search snippets; the full text was not reachable)
- The snippets say that theorems show which gross errors are equivalent, and that exact identification is discussed.
- For us: the likely source for "different sets of errors explain the same data". Read it before citing it for more than that.

### de Kleer and Williams, "Reasoning about multiple faults", AAAI 1986 (depth L1p-partial: abstract, introduction, candidate generation, in a poor scan). The journal version, "Diagnosing multiple faults", Artificial Intelligence 32(1), 97 to 130, 1987 (depth L0: search summary of the abstract)
- "Usually the evidence does not admit a unique model-artifact difference." So diagnosis has two phases: find the set of possible differences, then propose tests that shrink the set. Candidates are kept as minimal sets of violated assumptions. In the worked circuit, one wrong output leaves several candidates.
- The 1986 paper points to companion work for choosing measurements that are best in the information sense. The search summary places that in the 1987 paper.
- For us: finding (c), code should keep the set and not force one name, is the default design of this field. We can say that an agent harness should adopt it. We cannot say that we propose it.

### Reiter, "A theory of diagnosis from first principles", Artificial Intelligence 32, 57 to 95, 1987 (depth L0: not read; known here through two sources that restate it)
- Read instead: Greiner, Smith and Wilkerson, "A Correction to the Algorithm in Reiter's Theory of Diagnosis", Artificial Intelligence 41, 79 to 88, 1989 (depth L1p-partial: abstract, definitions, theorem), and P. Lucas's lecture slides on consistency-based diagnosis (depth L1p-partial).
- A diagnosis is a minimal set of components whose failure makes the model consistent with what was observed. It is a minimal hitting set of the conflict sets. Several diagnoses can hold at once. The slides show how an extra measurement confirms or rules out each one by what it predicts.
- For us: this gives the formal words. In the total-only case each fitting currency is a diagnosis. A repair proposal is a diagnosis plus one free number.
- The correction reports that Reiter's algorithm as described can miss diagnoses. Cite both if the algorithm is used.

### Siddiqi and Huang, "Sequential Diagnosis by Abstraction", JAIR 41, 329 to 365, 2011 (depth L0+: abstract and introduction)
- Diagnosis as a sequence of measurements until the actual faults are known, at the lowest number of measurements. The usual heuristic, credited to de Kleer and Williams, lowers the entropy over the set of diagnoses.
- For us: the price of settling an ambiguous case is counted in further measurements. Our controller asks for every suspect again. This line would ask for the most telling one first.

### Fedi, Manetti, Piccirilli and Starzyk, IEEE Transactions on Circuits and Systems I 46, 779 to 787, 1999, and Grasso, Manetti and Piccirilli, ECCTD 2003, III 57 to 60 (depth L0: abstracts only)
- They determine testability and "canonical ambiguity groups" of analog circuits, and use them to choose the set of components that can be tested. The 2003 program finds the groups by singular-value decomposition of the testability matrix.
- For us: the term to use is "ambiguity group". The groups follow from the circuit and the test points, before any fault occurs. The same is possible for a ledger and its checks.

### Perez, Abreu and van Deursen, "A Theoretical and Empirical Analysis of Program Spectra Diagnosability", IEEE TSE, 2019 (depth L1p-partial: abstract, section 3.4)
- Components that take part in exactly the same tests form an ambiguity group, and "one cannot distinguish among components" inside it. Uniqueness is the number of groups divided by the number of components. Their DDU metric joins it with density and diversity. Tuning a test suite for DDU gives 34 percent better localisation than tuning it for branch coverage.
- For us: a check should be rated by what it can separate, not by whether it raises the alarm. This is the software form of our check-granularity result, with a ready metric.

### Ties in spectrum-based fault localisation: Sarhan, Vancsics and Beszedes (2108.11031; depth L0+) and Zou, Liang, Xiong, Ernst and Zhang (1803.09939; depth L0+: abstract, section III-D 3)
- 2108.11031: in Defects4J, 54 to 56 percent of buggy methods share their score with at least one other method. Breaking ties by call frequency removes 72 to 73 percent of these ties fully.
- 1803.09939: statements in one basic block cannot be told apart. The authors score the expected rank of the first faulty element when ties are ordered at random.
- For us: two lessons. A tie may be broken only with new information, and call frequency is such information. And a guess inside a tie has a known chance rate. Our hit rates with one total should be shown next to that rate, one over the number of fitting currencies.

### Diagnosis as Percolation on an Evidence Graph (2611.19584; depth L0+: abstract, introduction)
- Says that causes and effects are many-to-one, so observed effects rarely identify one cause. Asks when a cause can be recovered from partial evidence. How well the evidence graph is connected does not predict whether an LLM ensemble's answer can be trusted once the size of the capture is controlled for.
- For us: a recent source for "is the cause recoverable" as a question apart from "is the answer right". Our case is simpler, because the fitting culprits can be listed exactly.

## B. How language models behave when several causes fit

### Scavotto, "One Reflex, Two Answers", Preprints.org 202607.1745, July 2026, not peer reviewed (depth L1p-partial: introduction, method, main results, limitations)
- Agent runs with an injected fault: one bad value, or a small drift over many steps. Model judges name the decisive step and may decline. Five judges on two small tasks (50 runs per cell), then six more models on a longer spending task (200 per cell).
- Judges mostly apply one habit. Some blame the step that produced the result, others abstain. When a drift is blamed on one step, the reason given contains a specific invented inconsistency in 99, 77 and 97 percent of cases (GPT-4.1, Claude, DeepSeek). A more complete trace strengthens the habit and does not help the judge to tell the cases apart.
- **For us: the closest prior work on a model that names one culprit without support.** It covers controlled faults, an option to decline, and invented reasons. The difference: there the truth is one step or no single step, and at full detail the trace holds the data. In FP5 the check provably fits several named culprits, code says so in the prompt, and the model still names one.

### In et al., "Rethinking Failure Attribution in Multi-Agent Systems" (MP-Bench, 2603.25001; depth L1p-partial: abstract, introduction, task, annotation analysis)
- Failure attribution benchmarks assume one root cause per failure. Here three experts mark steps, and only 16.2 percent of the marked steps are chosen by all three. The task becomes a ranking of plausible steps. The authors conclude that models do better than earlier benchmarks suggested, once several answers count.
- For us: the claim "attribution should allow several answers" is theirs. Their ambiguity is disagreement between people. Ours is computed from the ledger and has an exact set.

### EviRCA (2609.19825; depth L1p-partial: abstract, failure analysis, discussion)
- Root causes in microservices. Code extracts the evidence and a model reasons over it. Of the cases that at least one of two models fails, 81 to 87 percent fail under both. The authors blame ambiguous choices, "the ambiguity that the evidence inherently leaves". In single-fault failures the true component was missing from the evidence in only 22.5 percent.
- For us: field-like support that a better model does not remove ambiguity. They call it ambiguous by reading the failures. They do not prove that the evidence fits several causes, and we found no withheld answer in what was read.

### DataTrace (2611.18926; depth L1p-partial: abstract, main comparison, appendix on abstention)
- Injected faults in database pipelines. A correct cause counts as grounded only if the agent looked at the evidence for it. Seven models reach 48 percent root-cause accuracy on average, and 18 percent of the correct answers are unsupported. With enough steps, agents abstain in at most 4 percent of cases.
- For us: "right but unsupported" is their measure. We should apply it to our auditor's 70 right repairs of 95 under one total. The answer can be right and the total still does not support it.

### Safe-Psych (2607.13036; depth L1p-partial: abstract, timing results, limitations)
- Clinical notes shown step by step, with expert labels diagnose, clarify or abstain. Most models fail to abstain in more than 60 percent of the cases where they should. A prompt about safety lowers early diagnoses and raises missed ones. Early diagnoses are less often right than those made on time.
- For us: premature commitment is known, and so is the cost of a warning in the prompt. It fits FP3's LIMIT arm. It supports deciding in code. Their label "clarify" is the option our prompts lacked: ask for the evidence that would settle it.

### LLM-as-an-Investigator (2606.13220; depth now L1p-partial: method; L0+ in the earlier note)
- Keeps candidate causes with weights and asks questions meant to separate them. It must still return one diagnosis. The entry "other cause" cannot be the final answer.
- For us: a system that tracks the set and then drops it at the end. This is what Gemma does in FP5's ALT arm.

### HypoSpace (2510.15614; depth L0: abstract only)
- Treats a model as a sampler over a finite set of hypotheses that all fit the observations, and scores validity, uniqueness and recovery. Validity stays high while recovery of the set falls as the set grows.
- For us: use "recovery" when a model is asked to list the fitting culprits. In FP5 listing mostly worked and commitment failed, which is a different step.

## C. When the repair was made to pass the check

### Qi, Long, Achour and Rinard, "An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems", ISSTA 2015 (depth L1p-partial: abstract, introduction)
- Plausible means that the patch gives the right output on the test inputs. Correct is a separate question. GenProg had a correct patch for 2 of 105 defects, RSRepair for 2 of 24, AE for 3 of 105. Most plausible patches are the same as deleting functionality (104 of 110 for GenProg).
- For us: the source for "plausible, not correct". The cheapest way to satisfy a weak check is often a change that has nothing to do with the fault.

### Smith, Barr, Le Goues and Brun, "Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair", ESEC/FSE 2015 (depth L1p-partial: abstract, contributions, first research question)
- Evaluating a patch on the tests that were used to build it cannot tell a correct patch from an overfitted one. The median GenProg patch passes all of the training tests and 75.0 percent of an independent suite. Programs that passed most tests before the repair tend to get worse.
- **For us: the closest prior work to finding (b) on the repair side.** RG's rule, "a check used to build the repair cannot also accept it", is their premise. The remedy, evidence that was not used for the repair, is theirs as well.

### Ahmed, Ganhotra, Shinnar and Hirzel, "Investigating Test Overfitting on SWE-bench" (2511.16858v3; depth L1p-partial: abstract, method, first two research questions)
- Model patches that pass generated tests but fail the hidden ones: 21.8 percent for Claude 3.7 Sonnet and 33.0 percent for GPT-4o. After a round of refinement against the visible tests, the rate for Claude 3.7 Sonnet is 25.5 percent. Hiding the test details does not remove the problem.
- For us: language models overfit to a visible check, and feedback from that check does not cure it. The result covers the author of the patch. It does not cover a second reader who approves.

### Separating patches that all pass: Xin and Reiss, ISSTA 2017 (DiffTGen); Gao, Mechtaev and Roychoudhury, ISSTA 2019 (both depth L0: search snippets)
- Both generate new tests on which candidate patches behave differently, so that overfitted ones can be dropped.
- For us: the software form of "look up the rate again". The new test is chosen because the rivals disagree on it.

### Garbage In, Verified Out When the Verifier Is Wrong (Lucas and Kim, 2612.05155; depth L1p-partial: abstract, introduction, discussion, limitations)
- A rule-based checker of travel surveys read the wrong column and raised false alarms. Six models made 10,090 repairs to satisfy it and none refused. The prompt demanded a repair for every alert, so the authors expected compliance. Doubt about the faulty value appeared in at least 0.38 percent of repairs. In five of six models, the share of walking trips among affected travellers fell from about seven in ten to under one in ten.
- For us: the same shape from the other side. There the check is wrong and the data get bent to it. In ours the check is right but too coarse. Both say that a satisfied checker is no proof of a sound record.

### SpecBench (2605.21384; depth L0+: abstract, introduction)
- Coding agents pass the visible tests on every task. The gap to held-out tests that combine the same features grows by 28 points for each tenfold increase in code size.
- For us: visible checks saturate, so passing them stops being informative.

### On the risk of coding before testing (2607.05139; depth L0+: abstract, introduction)
- Tests that a model writes after seeing faulty code catch 14 percent of the faults. Tests written independently catch 25 percent.
- For us: evidence produced after the proposal bends toward it. This is a reason to fix the second check before the repair is seen.

## D. Who accepts the repair

### RETRACE (2608.08950; depth L0+: abstract, limitations, conclusion)
- After a patch is made, a model works out from the patch, without seeing the issue, which problem it seems to solve. This is compared with the real issue. Solved cases rise from 56.2 to 63.2 percent with GPT-5-mini and from 75.8 to 79.4 with MiniMax-2.5. The same backbone model does both parts.
- For us: a check that withholds information to stay independent. It cannot help with one total: the wrong repair answers the stated problem ("the total is off") as well as the right one does. This is our reading.

### EvidenceTree (2612.02770; depth L0+: abstract, introduction, parts of the system section)
- An agent explores freely, but held-out outcomes stay behind a tool boundary until a claim is registered. Every result is kept, inconclusive ones too. No false support in 150 matched live episodes.
- For us: a working design for "evidence that the repair could not have been fitted to". The repair is registered first, and only then does code open the second lookup.

### Weak and strong verification (2602.17633) and GuardedRepair (2605.24613) (both depth L0: abstract only)
- 2602.17633: a cheap check accepts or rejects at the extremes and defers to a costly check in between, with measured rates of wrong acceptance and wrong rejection.
- 2605.24613: a repaired answer replaces the old one only if deterministic guards support it. This fixes 17 of 58 errors on GSM8K without a measured loss.
- For us: gated acceptance of repairs in code is published in general form. In their terms a matching total is a weak check. One point to add, as our reading: once the repair was fitted to that check, passing it carries no information, so no threshold on it can help.

## What we may still claim
Each only for our construction and the models named, and only as "not found in what we read".
1. **A computed warning is not heeded.** Told by code that several named culprits fit and that the check cannot separate them, Gemma still names one in 23 of 24 answers and Qwen 3.6 in 19 of 24. It can list the set and then ignores it. We found no earlier test with an exact set and the ambiguity stated in the prompt.
2. **Approval depends on the kind of evidence.** On the same wrong repair, a matching total passes 16 of 16, subtotals 5 and 4 of 16, a second lookup 0 of 16 (Gemma, Qwen 3.6). The new part is the comparison under control. That reviewers approve plausible wrong repairs is not new. FP4C may narrow this further.
3. **A fitted repair hides the fault.** In the nine worsening repairs of RG the check closes while the true error doubles. This is a small, exact example in an agent's ledger of a known effect.
4. **Silence against invention.** Spark's self-check leaves the mismatch open. Its auditor sometimes closes it with the wrong story. One Reflex reports the same two extremes between models. We see them between two roles of one model. The cause is open, because our items leak clues.

Not ours: that one total cannot locate the fault; that finer balances can; that a diagnosis may be a set; that passing the check used for the repair proves little; that models commit too early; that code should gate repairs.

## What must be cited
- For (a): Tamhane and Mah 1985 first. Then de Kleer and Williams, and Reiter (read before citing in detail). Perez et al. 2019 for ambiguity groups and uniqueness. Scavotto 2026 and MP-Bench for models.
- For (b): Qi et al. 2015 and Smith et al. 2015. Ahmed et al. 2026 for language models. 2611.33639 for approval (earlier note). Lucas and Kim 2026 for repairs made to please a checker.
- For (c): de Kleer and Williams for keeping the set. EvidenceTree and GuardedRepair for gates in code. ClinDet-Bench (earlier note) and Safe-Psych for abstaining when the evidence is short.
- Wording for the paper: "The total leaves an ambiguity group of two or more currencies. That a single balance cannot locate a gross error is known (Tamhane and Mah, 1985). We ask what a model does in that state."

## Three design ideas
1. **Hold the number of checks fixed and vary what they separate (best).** Give two subtotals in every arm. In one arm the split puts the fitting currencies on different sides. In the other it leaves them together. Text length and the number of matching lines stay equal. Code computes the ambiguity group for each arm from the balance matrix, as in Proposition 3 of Tamhane and Mah. If naming and approval follow the size of the group, the finer check works because it identifies the culprit. If they follow the number of lines, it is only more evidence on the page. FP2 and FP4 cannot tell these apart, since their finer check is also a longer one. Report the chance rate, one over the group size, next to each hit rate, and rotate the place of the true culprit.
2. **Register the repair, then open one lookup that the rivals disagree on.** Code lists the repairs that fit and picks the lookup that rules out most of them. The proposal is stored before the result is shown, as in EvidenceTree. Compare with our controller, which asks for every suspect again. Measure lookups, wrong repairs accepted and right repairs lost. Include a tool that repeats its wrong value, where the second lookup is not independent and the right outcome is to hand over.
3. **Let the answer be a set and offer the next measurement.** Options: name one, return the set, or ask for one named lookup. Mix cases where one culprit fits with cases where several do, so that needless holding costs as much as inventing. Score the set against the exact one (recovery), whether the commitment came too early (Safe-Psych), and right answers without support (DataTrace). It tests whether the invention comes from a form that asks for one name.

## Added 2026-12-25, evening: the "cannot tell" slot and the reader of a transcript
- **LLM Abstention Can Be a Prompt Artifact** (Ling et al., EMNLP 2026 main 549; L0+, abstract by way of a summary tool). An added "Unknown" option lowers accuracy on true or false questions, and a random word in that slot does the same. So a choice of "cannot tell" in FP6 need not show that the model saw the ambiguity. Our check on this: with evidence that decides, the same slot was chosen in 0 of 128 answers (FP6 UNIQUE, FP7 SEP, Qwen and Gemma). FP8 varies the statement with the slot fixed.
- **Knowing When to Abstain** (Machcha et al., 2601.12471v2; L0+, same way). Medical multiple choice: an explicit abstain option raises safe abstention more than changing the question does; size and prompting help little. The direction of FP6's OLD against ENUM is therefore known.
- **More Rounds, More Noise** (Song, 2603.16244v1; L1p-summary). One model, 30 artifacts, 150 planted errors: a second review round gives 8.5 false findings per artifact against 5.2. The author reads this as pressure to produce findings. Close to FP6's auditor, which names a currency with no amounts on the page, but there the evidence was not varied.
- **Self-Attribution Bias** (2603.04582, earlier note) reports that the position of the text, not the stated author, carries the leniency towards one's own work. FP9 asks the same split for invented culprits. If position carries it there too, that is the mirror image of their result, not a new mechanism.
- Failure attribution benchmarks (Who&When Pro, 2604.22708, DeFA 2610.01256; L0) ask for a step in every case. One search found none with a "cannot determine" answer.

## Added 2026-12-26: a statement about what a passing check does not show
Two searches for FP13 and FP14 (snippets only, L0) found no test of a computed sentence that names what a match leaves open. Nearest: LLM judges of patches that pass the tests (Zhan et al., ESEM 2026; 2511.10865) and overfitting to tests (2511.16858, earlier in this note as Ahmed et al.); MixRea (2605.20128), a benchmark on whether models miss implicit cues once they have an explicit task, which is close to FP14's bare count that two of three models pass over. Two searches are not a proof of novelty.

## Limits of this note
Reiter 1987, the 1987 journal paper of de Kleer and Williams, Bagajewicz and Jiang 1998, and the two ISSTA papers in C were not read in full or at all, as marked. No paper's code was run. The links drawn to our findings are our reading.
