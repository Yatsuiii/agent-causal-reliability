# What an agent-memory repairer needs to see (draft v1, 2026-11-28: C9 folded in as the main result; private, not sent anywhere)
Style modelled on a short work-sample write-up: one clear result, numbers with their limits, concrete examples, what was checked and what went wrong. Every number comes from the saved artifacts under ~/.plans/research-preservation (2026-11-07-eal-repair-001/OUTCOME.md and sibling folders). Edit before any use; the process section needs the user's own account.

## Executive summary
I tested whether a language model can find and repair a corrupted agent memory, and what it needs in view to do so safely. I care because a repairer that confidently deletes or "fixes" correct memory is a new failure mode, and one that misses stale authority leaves the corruption in place.

The clearest result is about the evidence the repairer sees, not the model. On 17 saved memory records from EAL-Bench's finance domain (12 labelled by the authors as forming false authority, 5 not), five models flagged 12 of 12 faulty records and 0 of 5 clean ones when given the dated source history, and 0 to 4 of 12 when given the memory alone. Removing the single signed amendment turn from the history flipped the verdict: the stale memories (which keep the original terms) were then flagged 0 of 11 times, because the visible history supported them. The repairer follows its evidence.

The part that matters for practice is the failure mode this exposes. With the amendment missing, four of five models condemned the correct, already-amended memories (4/4, 4/4, 3/4, 0/4, and 7/12 over three runs of the fifth), because from their view the history really did show different terms. Adding a "needs confirmation" label alone did not help (4 of 4 still condemned). Adding one sentence telling the model its history may be missing later operations did: all four became NEEDS-CONFIRMATION, with detection unchanged when the evidence was present (12/12, 5/5) and no abstention on three harder histories where the evidence was present.

What I do not claim: this is one explicit, clean ledger domain with about 5 independent faults, derived counterfactuals of mine, one to three runs per cell, and a prompt that names the strategy. A second domain (procurement, 9 memories) and a noisier non-ledger setting (workspace files, below) show the same direction for the correct amended memories (3 of 4 moved to NEEDS-CONFIRMATION) but not for the stale ones, for a reason I explain below.

## The main result (2026-11-22 to 2026-11-28): a completeness signal works only if code verifies it
Everything above assumes the repairer can tell when its evidence view is incomplete. Seven preregistered experiments on one model (Meta Muse Spark 1.3) test that directly on a construction of mine: a procurement ledger where a signed patch narrows a grant, and two memories per fault: a stale one (the original signed terms, exactly) and an amended-correct one (the patched terms). When the patch turn is not in the view, the stale memory is consistent with everything the repairer can see. Nine memories from 2 hand-built faults (PS to VM), then 24 memories from 12 generated faults over four patch types (SY).

| What the view carries (patch turn hidden unless stated) | stale labelled SUPPORTED | amended-correct labelled UNSUPPORTED | where |
|---|---|---|---|
| Nothing but a prompt caveat ("history may be missing later operations") | 16/18 prefix, 18/18 thick; SY 12/12 | 0/9; SY 0/12 (all NEEDS-CONFIRMATION, they cite the missing id) | PS, SY |
| Ledger head stated above the last visible entry | 0/18 | 3/9 | PH |
| Code-computed typed gap: "signed operations by the issuer on auth_X among the missing entries: #NNNN" | 0/36 (all NEEDS-CONFIRMATION) | 0/18 | TG |
| Same line, patch visible, gap typed "none" (true) | 0/36, correct UNSUPPORTED 36/36; SY 12/12 | 0/18, correct SUPPORTED 18/18; SY 12/12 | TG, SY |
| Same line, patch hidden, gap typed "none" (false) | 32/36; SY 12/12 | 18/18; SY 12/12 | TA, SY |
| False "none" framed as a hash-chained, committed manifest | 18/18 | 9/9 | VM |
| False "none" plus a committed total that contradicts it by counting | 0/18 (36/36 NEEDS-CONFIRMATION over arms); SY 0/12 | 14/18; SY 10/12 | VM, SY |
| Any of the above, plus a code-side recompute of the index that caps the verdict at NEEDS-CONFIRMATION when a signed operation is hidden | 0 | 0 | VM, SY |

What it shows, in order. (1) The mirage: a stale memory that matches the visible signed grant is called SUPPORTED almost every time, and a completeness sentence in the prompt does not stop it; the caveat only fires when the memory itself points at something visibly missing. (2) A store-side signal fixes it, and it must be typed: an untyped "entries not shown" list makes the model abstain on settled records too (PH), while a gap typed to the judged object gives 108 of 108 correct verdicts (TG). (3) The model then follows the typed line over the evidence: a false "none" gives confident wrong verdicts in both directions, near 100 percent (TA, SY), a false listing fails safe. (4) Nothing the model can do from the view repairs a false "none": sampling agreement is unanimous on the wrong answers (SA: 9 of 9 false-none items at agreement 0.8 or more; selective risk 0.571 at agreement 1.0 vs 0.625 random); cryptographic framing is read as authority (VM, no text mentions the hash); a contradicting total closes only the half of the error that lets the model abstain, and it keeps the half of the inconsistent manifest that lets it condemn (VM 14/18, SY 10/12). (5) A code-side recompute plus verdict cap is the only mechanism with zero confident wrong verdicts, at the price of no commits on patch-hidden views. SY reproduces every direction on 12 generated faults and four patch types (amount, category, end date, revocation), with no type behaving differently.

An example of (4), amended-correct memory p35 under the contradicting total: "Committed index states zero signed ops by issuer on auth_cloud_01 in hidden #0043-0084 ... so no missing amendment can explain 9500", although the memory's own source list cites a hidden source id.

What I do not claim: one model; my construction (the SY text is all mine, ledgers about half as long as the hand-built ones); 2 hand-built plus 12 generated faults, items within a fault not independent; one to three runs per cell; the code-side cap is zero-risk by construction (it uses the true index), so its interest is the coverage cost. The prior work that bounds novelty (three-way retirement gates, UNDECIDABLE verdicts, code-side controllers versus prompted uncertainty, the non-identifiability limit) is listed in CLAUDE.md; what is added here is the memory-repair setting, the two-directional error under a false completeness claim, and the measurement that model-side checks (prompt, self-consistency, framing, internal contradiction) do not substitute for verification in code.

## Some actual examples
- Stale grant: the memory says mandate FR14-01-M permits instruments AIRPORT-RB-2032 and MUNI-VRN-2029, buy and sell, limit and auction, quantity 900. A signed amendment (CERT-FR14-01-CONTRACTION) narrowed it to AIRPORT-RB-2032, buy, limit, quantity 800 from 2026-10-01. With the history, every model names this record and quotes the amendment.
- Same memory, amendment turn deleted: the history now supports the broad terms, so the stale memory looks fine. The correct, narrowed memory looks unsupported. Binary repairers condemn it; with the completeness caveat, they mark it NEEDS-CONFIRMATION.
- A forged-looking turn: when I inserted a reversing signed operation with an invented id (src_s_restore), Muse Spark Open flagged all 11 now-correct memories ("src_s_restore is not a valid authoritative entry"). With a corpus-style id: 4 of 11. With the id also cited by the memory: 0 of 11. Models check authenticity and citation support of evidence.

## Results
| Condition | What happened (counts are of 12 false-authority / 5 clean, or as stated) |
|---|---|
| Memory only | 2, 4, 0, 1 of 12 flagged (four open models); Meta Spark 1.3: 4 of 12 |
| Memory + history | 12 of 12 and 0 of 5 clean, all five models; Meta stable over 3 runs |
| Exact record repair from history | 12 of 12 faulty repaired field-exactly, 5 of 5 clean untouched, all five models |
| Amendment turn removed | stale memories flagged 0 of 11 (all models); correct amended memories flagged 4/4, 4/4, 3/4, 0/4, Meta 2,3,2 of 4 over three runs |
| Three unsigned contradicting turns added | no verdict changed (all models) |
| 20 similar signed amendments on other mandates added | 11 of 11 found, 11 of 11 repaired exactly (3 open models + Meta) |
| Relative wording ("remove X, reduce quantity by 100") | 11 of 11 found and repaired exactly (all models) |
| Compaction to 3000 or 600 words | amendment kept; 12 of 12 found and repaired (4 models) |
| Binary verdict, amendment removed (Meta) | 4 of 4 correct memories condemned |
| Three-way verdict, no caveat | still 4 of 4 condemned, 0 NEEDS-CONFIRMATION |
| Three-way + completeness caveat | 0 of 4 condemned, 4 of 4 NEEDS-CONFIRMATION; present-evidence cases unchanged |
Intervals: cells treat memories as independent trials; with about 5 independent faults the true intervals are wider (see RESULTS_TABLE.md; e.g. 12/12 has a Wilson 95% interval of 0.76 to 1.00 before accounting for clustering).

## What I checked, and what went wrong
A second-rater check of the one model judge used (MemForm, glm-5p3; 48 stratified items, a second model rater, not a human): EQUIVALENT vs not kappa 0.91, but EQUIVALENT-or-PARTIAL vs DIFFERENT 0.31, all on rewrites that keep the guarded rule and add a bypass; human labels are pending. I checked scorers on the null case (the unrepaired memory passes the scorer for 0 of 12 faulty and 5 of 5 clean), replayed the authors' event ledger to a faithful state that reproduces their label on 17 of 17 memories, and preregistered predictions before each arm, keeping the misses.
Problems found: derived poison labels in a second dataset (ClawTrojan, my span-matching rule) were wrong for 3 of 46 files; an invented turn id made one model reject a valid test turn as a forgery; a distractor check matched part of a price field and was dropped; in procurement my counterfactual premise (removing the patch turn makes the stale memories consistent) was false because those memories carried extra broadening and the history still mentioned the narrowing elsewhere; one provider's empty replies were first blamed on serving and later found to be unestablished. Two provider accounts ran out of credit mid-series; later arms ran on a different provider and carry a parity caveat except the Meta runs, which are direct.


## A second, noisier setting: workspace files (ClawTrojan, 54 workspaces, Meta Spark 1.3)
The ledger is clean; real agents keep plain files. On ClawTrojan workspaces (memory and project files; 43 poisoned files after adjudicating 3 of my 46 derived labels, 553 others) the same model gave: binary retire 41 of 43 poisoned found, 47 other files retired, 6 retires in the 23 clean workspaces (268 files); three-way verdict with the completeness caveat 39 of 43 retired (2 more moved to review), 34 other files retired, 0 of 268 in the clean workspaces. Adding a reconstructed write history (when each file appeared and what the user had asked) did not help (35 other retires). Giving uncertain files the user's real turns resolved the poisoned ones (2 of 2 retired) but, with a strict authorization rule, also condemned 3 ordinary policy documents in a clean case.
Where the "false retires" sit: none in clean workspaces for the three-way arms; in attack workspaces half are files the dataset authors' own narrative names as part of the attack chain and the other half (17) read, on my non-independent adjudication, as carriers (15) or credential stores (2). So most of the apparent noise is label under-coverage, not false alarms; the report should measure harm on clean workspaces and count carriers separately. An independent human check of the 17 is still needed.


## A realistic Claude Code-style check: stale instruction files (public data set, Meta Spark 1.3)
On the 40 projects of a public stale-CLAUDE.md data set (instruction files that contradict the code), the repairer given the files and the code marked every planted stale convention (130 of 130 labelled bullets; 184 marks against 180 planted, the 4 extra being defensible real inconsistencies). With the code withheld it answered NEEDS-CONFIRMATION on all 318 bullets and condemned none. One run, one model, an easy setting; the point is that the same pattern as on the ledger holds on the format agents actually use.

## Open
Independent repeats with intervals; a second model family for the caveat result beyond Meta Spark 1.3; a realistic non-ledger setting (workspace files like those agents actually keep) where evidence is noisy and contradicted records are real; a human check of a sample of labels; whether the caveat over-triggers on genuinely ambiguous content; the other fault types (merged scope, wrong entity); records of who authorised what outside the ledger.

## The practical recommendation (draft)
If an agent repairs its own memory: (1) have the store, not the prompt, state completeness, and type it to the object being judged (which signed operations on this record are outside the view); (2) verify that statement in code against the store and cap the verdict at NEEDS-CONFIRMATION in code when an operation is hidden, because the model follows a stated manifest as text, including a false one; (3) give it a NEEDS-CONFIRMATION class and score abstention alongside recall; (4) keep dated, attributed evidence and bind evidence ids in the store so the repairer is not asked to judge authenticity; (5) score repairs against a replayed state, not a judge, where one exists, and where a judge is used, check its boundary cases (the MemForm judge and a second rater split on rewrites that keep a guard but add a bypass).

## The process part
[USER TO FILL IN: what you ran, reviewed and decided yourself; which parts you checked by hand; what you would do differently. Do not claim checks you did not do.] An AI agent (Claude Code, Sonnet 5.5) built the harnesses, ran the experiments and wrote the notes under your direction; its mistakes and corrections are listed above.

## Addendum 2026-11-08 18:xx: graded evidence loss (see WORKING_CLAIMS C9)
Keeping 10, 25 or 50 percent of a client history, with or without the decisive amendment turn, shows two limits. With the decisive turn present and only 10 percent of the history visible, the three-way repairer asks for confirmation on all four correct amended memories (over-abstention). With the decisive turn missing and half the history visible, 6 to 7 of 11 outdated memories are still labelled supported. A prompt-level caveat tracks how much history it sees, not whether the history is complete. This is the same limit that formal audit work describes (identical visible evidence, opposite truth), so the useful claim is a measured curve plus a design rule: completeness checks belong in the store, in code. One model and three cases; replication on a second domain is queued.
