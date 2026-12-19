# IGL: how much of the IG gap probe can a surface-text classifier do? (preregistered 2026-12-19, daily tick, offline, $0)
Day rule: today's tick. Paid budget is nearly spent (about $3.8 tracked left of $90; no paid run without the owner's OK), so the day's slot is an offline analysis on frozen data. No model is called.
Why now: the 2026-12-19 reading (survey-notes/survey/internal-unanswerability-probes-ig.md) found that the closest probing work (Kaminski et al. 2610.08413) reports every probe next to a TF-IDF baseline and a lexical residualization, and that turn-level probes there match but do not beat bag-of-words. IG (research/2026-12-16-internal-gap-probe-001, frozen, results not yet in) has a label-shuffle control but no surface baseline. Its G and C views differ only in source-id numbers after the removed line. This analysis measures, before IG's results arrive, what a text classifier gets on the same LOCO splits, so that IG's P2 and P3 can be read against it. IG's own predictions and thresholds are NOT changed.
Data: research/2026-12-16-internal-gap-probe-001/items_IG.jsonl (sha256 checked against that folder's FREEZE.sha256 before running). 36 cases x views V, G, C.
Method (igl.py): leave-one-case-out logistic regression (C=1.0, max_iter 2000), the same split as ig_core.paired_probe, with the vectorizer fit on the training fold only. Three surface baselines:
- W: word TF-IDF, sklearn default token pattern, unigrams and bigrams (an id such as src_67cfaca2_041 is one token).
- D: digit-split TF-IDF, tokens [A-Za-z]+ or a single digit, unigrams and bigrams (closest to Qwen2.5, which tokenizes numbers digit by digit).
- Ch: character n-grams 3 to 5 (char_wb).
Plus a within-case label-shuffle control for each (seed 0), and a code gap detector (parse the integer suffixes of src_<case>_NNN ids; flag if they are not a contiguous run).
Predictions:
- L0: gap detector flags G 36/36, C 0/36, V 0/36.
- L1: W, G vs C LOCO accuracy <= 0.62.
- L2: D, G vs C LOCO accuracy <= 0.62.
- L3: Ch, G vs C LOCO accuracy <= 0.70.
- L4: W, V vs C LOCO accuracy >= 0.90 (the patch line's words are lexically distinctive).
- L5: every shuffled control <= 0.62.
Reading rule, fixed now: if L1 to L3 hold, an IG hidden-state G vs C probe at or above 0.75 is above every bag-of-n-grams baseline, which supports a relational (sequence-break) reading over a unigram one; it is still not proof. If any of L1 to L3 fails, IG P2 is read only as 'decodable from surface text too', and the IG OUTCOME must report the baseline next to P2 and P3; a residualization of the hidden states against that baseline (needs ig_states.npz from the owner's run) becomes the check. If L4 holds, the IG V vs C probe is lexical and is not a check on the id-pattern confound; the steering test (IG P4) is then the only check. Misses are reported; thresholds are not moved.
Limits: these baselines are linear in n-gram counts; a hidden-state probe can read nonlinear surface features (for example 'the last id is one higher than the line count') that no bag-of-n-grams baseline has, so passing L1 to L3 does not rule out a surface reading.
