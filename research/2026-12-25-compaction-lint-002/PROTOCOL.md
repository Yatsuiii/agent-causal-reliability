# RL: can plain code find changed rules in a compacted memory? (2026-12-25; offline, $0)

`lint.py` knows the user's 21 rules, finds each rule's subject in the memory and asks whether a restricting word still governs it. It was written and tuned on the 32 FINAL memories of CM2 (dev; census codes): 23 of 26 changed places flagged, 12 of 641 kept places flagged. That number is a fit and not a result.

## Test, run once after this file is committed
- `first`: the 32 FIRST memories of the same chains, coded by a blind reader (../2026-12-25-compaction-text-audit-001/blind). The same rules and writers, so an easy test. I have seen a few of its codes in the reader's report.
- `cms`: the 16 final memories of CMS, another writer (Qwen3.5-9B) that drops rules. Harder: other phrasing, and texts cut in mid item.

## Predictions
- RL1: `first`: at least 70 percent of N, I, G places flagged, at most 5 percent of kept places.
- RL2: `cms`: at least 90 percent of lost rules flagged, at most 10 percent of kept places.
- RL3: the key word test (is the subject still mentioned) finds none of the changed places in `first`, and most of the lost ones in `cms`.

## Failure reading
RL1 or RL2 fails on the kept side: the parser is fitted to the dev phrasing, and a check in code needs a fixed format for rules.

## The trivial alternative
Code can keep the original rules outside the summary and paste them back each time. For 21 known rules that costs about 180 words and needs no check. RL matters where rules are not listed anywhere but in the talk, or where an agent hands over only its summary.
