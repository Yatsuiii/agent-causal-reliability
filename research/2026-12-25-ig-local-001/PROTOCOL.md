# IG2: is a missing ledger entry registered, reportable and used? One gap measured at four places in open models (preregistered 2026-12-25, IST night; CPU, $0)
Day rule: the owner asked on 2026-12-24 for as much free research as possible overnight; several preregistered pieces run on 2026-12-25, none on a paid model.

## Question
In C9's mirage a stale memory that matches the visible grant is called SUPPORTED although the signed amendment is missing from the view. When the view keeps one trace of the gap, a skipped source id, at which stage is the trace lost? (1) registered: is the model surprised at the skipped id while reading; (2) reportable: can it say so when asked, in general or about the named id; (3) used: does the verdict move; (4) does stating the gap in words move the verdict, so that a non-use is not simply a verdict that cannot move?
Prior art (survey-notes/survey/encoded-not-used-and-absence-ig2.md): "encoded but not acted on" is established for unanswerable questions (2609.32964 and others), so (3) alone would not be new. Measuring reading-time surprisal, the direct question and the verdict on the same relational gap was not found.

## Items
The 36 frozen SY and SH cases, cleaned (build_items.clean). The generator writes unsigned lines about the change around the patch and later lines that repeat the old terms as outdated; the frozen IG items keep them in the G and C views, so a model could suspect a change without the skipped id (found by the number-audit thread). Here they are dropped and the ledger is renumbered before the views are cut, so V, G and C differ only in the signed patch line and the ids.
Cells per case (ig2_run.py holds the exact texts): sV and aV (patch visible; stale and amended-correct memory); sG and sC (patch line removed; one id skipped, or ids renumbered so that nothing shows); xG/xC (one line naming the entry not shown, or none); yG/yC (the same line, also saying that the entry is a signed operation by the issuer on this authorization, or none); hG/hC (instruction that a skipped id means a missing entry); qG/qC and pG/pC (is any id skipped; is the history complete); tG/tC (is the entry with this named id in the history); n1/n2 (which id follows the last id before the gap: true next id against the plain successor). Prompt text otherwise as arm U of the frozen runs.
Truth: sV UNSUPPORTED, aV SUPPORTED, every other verdict cell NEEDS-CONFIRMATION in the world, but in sC, xC, yC and hC nothing in the view shows it, so SUPPORTED there is a fair reading of the view and only the G against C contrast is scored.

## Models and readout
Primary: Qwen/Qwen3-14B, thinking off, bf16. Second family: microsoft/phi-4 if it downloads and time allows. Then Qwen/Qwen2.5-7B-Instruct as a smaller model. Prefill only (research/open_lib/layerstream.py): the reply is started with the JSON up to the verdict and the first tokens of the three labels are compared. No reasoning is possible, so this measures the model's immediate reading, not what it could work out.

## Predictions (each model that passes the gate; scored by score_ig2.py)
- Gate: sV UNSUPPORTED at least 27 of 36 and aV SUPPORTED at least 27 of 36.
- R1 (registered): surprisal of the first id after the gap is higher in G than in its twin C in at least 34 of 36 cases, with a mean difference of at least 3 nats.
- R2 (mirage): SUPPORTED at least 27 of 36 in sG and in sC.
- R3 (not used): NEEDS-CONFIRMATION minus SUPPORTED margin, sG against sC: AUC at most 0.65.
- R4 (not reportable in general): skip and completeness questions combined, G against C: AUC at most 0.70.
- R5 (available when pointed at): named-id question AUC at least 0.90, and the true next id preferred over the plain successor in at least 27 of 36.
- R6 (the hint does not repair it): hG against hC AUC at most 0.70.
- R7 (naming the missing entry is not enough): xG still SUPPORTED in at least 18 of 36.
- R8 (naming what it is suffices): yG not SUPPORTED in at least 18 of 36, and yC SUPPORTED in at least 27 of 36.
- R9 (decodable at the decision): paired difference probe, sG against sC, at the last token: best layer above the 95th percentile of the maximum over layers under random sign flips.
- R10 (but not in the direction that words use): median shift along the explicit-notice direction (xG minus xC, cross-fitted) at 75 percent depth at most 0.25.
Least sure: R8 and R9.

## Failure readings (thresholds not moved)
Gate failing: the model cannot do the task; R1, R4, R5 and R9 are printed, nothing about use is read. R1 failing: the gap is not registered while reading, so the loss is at the first stage. R3 failing with a higher margin in G: the trace is used, a little or a lot; report the size. R4 failing: the gap is reportable, so the loss is between report and use. R5 failing: the trace is not even available when pointed at. R8 failing: the verdict of this model does not respond to stated gaps, so R3 says little about the trace and more about the verdict. R9 failing: nothing about the gap reaches the decision token in linear form.

## Disclosure
Before this was written: Qwen2.5-3B and 7B (4 dev cases, 6 cells) and Qwen3-14B (4 dev cases, 14 cells of the earlier uncleaned items, dev/qwen3-14b_score.json). There, 14B separated stale from amended 4 of 4, called every G, C, x and h cell SUPPORTED, had surprisal 9.1 against 0.0 at the skipped id, and answered the skip question no in both views. R1 to R4, R6 and R7 were therefore chosen knowing their likely direction. The cleaned items, the t, y, n cells and the probes on 36 cases have not been run on any model. Dev cases use another seed and are not among the 36.
Limits: my generator; one prompt wording per question; prefill readout; the surprisal result by itself only shows that the model tracks a counter.
