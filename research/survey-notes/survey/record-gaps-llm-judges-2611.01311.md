# What Do LLM Judges Actually Verify? Matched Controls and Record Gaps for Document Currency (Shah, Kakade, Patel; arXiv 2611.01311v1, 31 Oct 2026)
Depth L1p-partial: abstract, introduction, related work, gap results and conditions read from the PDF text on 2026-12-25. Numbers are author-reported. Found while searching for IG2 and HO prior art.

## What they do
Judges check whether a cited document is still in force against an amendment record. 48 replacements from the IETF RFC index; half the links are removed from the record; four judges (Gemini 3.1 Pro, GPT-5.5, Claude Opus 4.5, Gemma 4 26B). Matched controls: the successor cited, the old document cited at a date before its replacement, an update that is not a replacement. A catch counts only if the stated reason is right. Predictions were committed before the runs, in a private repository.

## Results that touch C9
- With both texts and no record, the 24 faults whose link was removed are caught 23, 23, 17 and 13 times; with the damaged record in its authoritative form (it reads as in force) 1, 9, 9 and 0 times. A second draw of removed links repeats the drop.
- The drop also occurs when the line says only that no replacement is recorded, which is true.
- Presenting the record as an unverified note, or warning that it is incomplete, restores most lost catches for three judges and few for Gemma; false alarms on mere updates return with them.
- Most misses are silent: the reply does not mention a conflict.

## What this changes for this program
- C9's statement that no found work tests a FALSE completeness or absence signal is no longer correct. This paper shows, on real documents and four other model families, that a record that wrongly implies "nothing changed" suppresses detection. Our TA, VM, SY and SH false-none results are convergent with it, and it predates our November runs.
- What still looks different in ours (ASSUMPTION, based on this reading only): (1) in our false-none cells the evidence of the change is hidden, so the right answer is to abstain, while theirs is in view and the right answer is to flag; our TA arm with a false listing and the patch visible is the nearer match; (2) the typed gap line and its true and false forms at the level of single fields; (3) the counting contradiction (VM); (4) the controller that recomputes the index and caps, with its measured cost (RC). Their conclusion that a lookup does as well as a judge given a correct record supports the code-side fix.
- For HO (handoff on open models): their "unverified note" arm is the mirror of our DEMOTE framing. There, demoting the wrong record helps; in HD and HC2, demoting the right note hurts.
- For IG2: their gap has no trace in the view. IG2's skipped id is a trace.
