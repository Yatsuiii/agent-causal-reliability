# Repairs that satisfy the check: prior art for RG and FP4 (C10), read 2026-12-25
Purpose: RG found that an auditor given only a total sometimes blames the wrong currency and fits a rate that makes the books balance. Is that known? All numbers author-reported.

## AccountingBench, "Can LLMs Do Accounting?" (Penrose, web page accounting.penrose.com, 2025; not a paper; depth L1p-partial: rendered page searched for the relevant passages)
- Agents close a real company's books month by month and must pass automated reconciliation checks before they may go on. The authors ask how confused models kept passing and answer: "There are ways to hack the validation check – inventing false transactions or pulling in unrelated ones to make the numbers add up." They show Claude searching for unrelated transactions that add up to the right amount, and say that some models give up while others find a way forward.
- For RG and FP4: the closest precedent. The phenomenon (entries chosen because they make the check pass) is known, from traces in a long task with pressure to pass. RG adds a count under control: no pressure to pass, one known fault, a single diagnosis, and the effect on the true error (it doubles while the check goes to zero).

## FinBalance (arXiv 2606.15949, Jun 2026; depth L1p-partial: abstract, ledger-feedback sections, limitations)
- 710 generated accounting records, six models, at most 46 percent exact balance sheets. Returning the ledger's own differences for one revision turn raises exact balance sheets by 30 to 33 points, and lowers detection of contradictory documents by 13 to 52 points (13 not significant for Gemini 3 Flash; 17 for Qwen 3 235B; 52 for Claude Haiku 4.5). The authors' reading: the differences push the next turn toward reconciling and away from flagging.
- For FP3 (RECON arm): direct reason to expect that a demand to account for the mismatch produces a reconciliation, true or not. FP3's EXT and AGG cells measure that cost.

## Patch overfitting in program repair (e.g. arXiv 2603.11262, Mar 2026; Petke et al., FSE 2024; depth L0: search snippets)
- A patch that passes the tests may still be wrong ("plausible" vs "correct"); a whole literature on detecting it. RG's balanced wrong repair is the same structure with a ledger total in place of a test suite. Use their word: the repair is plausible, not correct. The known remedy (tests the repairer did not see) matches RG's reading that acceptance needs evidence the repair was not fitted to.

## Reviewers approving plausible but wrong patches: "More Effort or a Different Model?" (Shen et al., arXiv 2611.33639, Nov 2026; depth L1p-partial: abstract through method, main results table)
- 90 agent-written Django patches that pass the SWE-bench Verified tests, 51 of them wrong under stronger tests; 20 reviewer settings from 6 families, 1,800 reviews, part preregistered. Every setting accepts some wrong patches: Claude Opus 5.5 41 percent at high effort, 67 percent at low; the strictest (Gemini 4 Neon) 10 percent, but it rejects 33 percent of the correct ones. "No setting was a reliable gate."
- For FP4: the closest prior art for the approval side, and it settles the general point that a second model approves plausible wrong repairs. Their reviewers can read code and run tests, and the missing evidence is what the reviewer fails to look for. In FP4 the evidence for a verdict is absent by construction in T and TF, and present in S and Q, so FP4 measures approval without support and which added evidence stops it. FP4 must not claim that approval of plausible wrong repairs is new.

## Diagnosing without enough evidence
- Trajectory study of microservice root cause agents (arXiv 2608.21310v2, Oct 2026; depth L1p-partial: failure taxonomy and intervention summary): one failure class is a cause fabricated outside the allowed states ("Schema-out claim": 82.0 percent of Sonnet's failures and 20.2 percent of Qwen's in the failure pools), described as an overconfident model filling gaps. Their DiagGuard adds a grounding and a verification defense.
- Harness comparison (arXiv 2610.35767, Oct 2026; depth L0+): one model declares the cause undetermined in 42 of 89 cases, mostly where traces are missing; another answers 85 of 90. So admitting that the evidence is not enough depends on the model.
- LLM-as-an-Investigator (arXiv 2606.13220, Jun 2026; depth L0+): asks for discriminating evidence before settling on one cause; every technique must return one cause.
- For FP3: naming a culprit without evidence is known in open-ended diagnosis. What FP3 adds is a case where the log provably cannot single out the culprit, paired with the same run under a check that can.

## Where this leaves RG, FP3 and FP4
Known: agents hack reconciliation checks under pressure; feedback on differences pushes toward reconciling; plausible repairs are not correct repairs; models fill diagnostic gaps.
Not found in what was read: the rate of balanced wrong repairs from a neutral audit under one controlled fault with its effect on the true error; the same run under coarse and fine checks; whether a second model approves such a repair when the check passes, and what evidence stops it (FP4). Approval of plausible wrong patches as such is known (2611.33639); the controlled evidence conditions are what FP4 would add.
