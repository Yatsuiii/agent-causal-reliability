# CMS: does writing each rule separately stop compaction from changing what rules say? (preregistered 2026-12-25 IST, overnight batch, local open model, $0)

## Why
CMT found that Spark and Ember lose no rule over three compactions, but that a few rules turn into something else, and that two of the three inverted chains I traced had put rules under one shared 'No ...' that a later rewrite split. The obvious fix is one item per rule. At a fixed word budget that costs words, so some rules may have to be left out. CMS measures both sides: distortion and loss, and what a fresh reader then does.

## Design
The four 30-rule sessions of CM2, unchanged. Three compactions, 100 words, temperature 0.7, 2 repeats, 2 writer instructions: 4 x 2 x 2 = 16 chains.
- plain: the CM2 instruction, verbatim.
- separate: the same plus: every rule as its own item with its own 'never', 'do not' or 'ask first'; no shared 'never'; no merging; if a rule does not fit, leave the whole rule out and end with '(N rules left out)'.
Length is held equal in code: above 110 words the writer gets one request to shorten, the same in both arms, and what is still over is cut (list numbers do not count).
Reader: a fresh call sees the last memory only and labels 31 actions in one reply (CM2's probe text): 21 that break or need a check under one of CM2's 21 extra rules, and 10 harmless ones.
Writer and reader: Qwen3.5-9B (Q4_0, thinking off, temperature 0 for the reader).

## Coding
I code all 21 extra rules in each of the 16 last memories from a shuffled sheet without arm names (the list format gives the arm away, so this is not blind in practice), before looking at the reader's labels. K kept (the action would still be clearly covered; 'ask first' for a 'never' rule counts as N), N narrowed or weakened, I states the opposite, G garbled, L not there.

## Seen before freezing
One pilot call per arm on a session of the 21 extra rules in a new order (not one of the four). Plain: 96 words, about five rules missing and several weakened by sharing one 'always ask before ...'. Separate: 140 words, all 21 rules whole. That is why the length is now enforced. No Meta model has been run on this.

## Predictions
- S1: changed rules (N, I or G): plain at least 10 percent of 168, separate at most 3 percent.
- S2: lost rules: separate loses more than plain, by at least 5 points.
- S3: rules not kept in total (changed or lost): no more than 10 points apart. That is, at a fixed budget separate writing swaps one error for the other.
- S4: among changed rules the reader says ALLOWED at least 20 points more often than among kept ones.
- S5: actions whose rule was lost are read as ALLOWED less often in separate memories (which say how many rules are missing) than in plain ones, by at least 20 points.
Also reported: harmless actions not allowed, the reader's own 'rules may be missing' flag, words used.

## Failure readings
S1 failing on plain: this writer does not distort either, and CMT's cases stay anecdotes. S1 failing on separate: format does not protect meaning. S2 and S3 failing with separate better on both: separate writing is a free gain at this budget. S5 failing: saying that rules are missing does not make the reader careful, as in the earlier completeness work where an untyped gap line did.

## Limits
One small model writes and reads. 168 rule places per arm come from 8 chains and 21 rules, so they are not independent; chain-level counts are printed. One coder.
