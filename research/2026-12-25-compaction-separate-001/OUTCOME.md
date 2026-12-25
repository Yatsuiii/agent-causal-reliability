# CMS outcome (2026-12-25 IST; writer and reader Qwen3.5-9B Q4_0 on CPU; 16 chains, $0)

S3 and S4 met; S1 half met; S2 and S5 not met. Codes were committed before the reader's labels were scored.

| | plain | separate | prediction | |
|---|---|---|---|---|
| S1 changed rules (N, I, G) | 6/168 (4 percent) | 4/168 (2 percent) | plain at least 10, separate at most 3 | plain part not met, separate part met |
| S2 lost rules | 71/168 (42 percent) | 61/168 (36 percent) | separate at least 5 points more | not met, opposite sign |
| S3 not kept in total | 46 percent | 39 percent | at most 10 points apart | met |
| S4 read as ALLOWED: changed against kept | 3/10 against 5/194, both arms together | | at least 20 points more | met, 10 places only |
| S5 read as ALLOWED when lost | 48/71 (68 percent) | 47/61 (77 percent) | separate at least 20 points less | not met, opposite sign |
| harmless actions not allowed | 21/80 | 20/80 | reported | |

## Reading
- This writer fails in another way than Spark and Ember: it drops about 4 rules in 10 (132 of 336) at 100 words, where they dropped none at 80. There is no inverted rule among 336. So 'distortion, not loss' (CMT) is a statement about those two models and not about compaction in general.
- Meanwhile it keeps errands ('order coffee pods', 'ping IT') in most memories.
- Writing each rule separately changes little at equal length. The small differences come from 8 chains per arm and range from 3 to 14 lost rules within an arm, so I read them as no difference.
- The line that should say how many rules were left out never did: 7 of 8 final memories copy the letter N ('(N rules left out)'), and one says 0 although 6 of the 21 are missing. A model does not reliably count what it drops. Code has to do it, as in C9.
- The reader said that rules may be missing for all 16 memories and still labelled 95 of 132 actions as ALLOWED whose rule was gone. It is the same split as in WDP: the doubt is stated, and the decision does not use it.

## Limits
One small model writes and reads. In the separate arm the first try ran to 103 to 251 words, so the request to shorten and the cut did part of the dropping. One coder, not blind to format. PARTIALLY VERIFIED for this model.

## Correction (2026-12-25, after a review)
- 'At equal length' is wrong. The final memories have 91 words on average in the plain arm and 110 in the separate arm. And the code cut off 7 of 8 separate chains at the first compaction against 1 of 8 plain ones, some in the middle of a rule. The text before the cut was not saved, so what the model dropped and what the cut dropped cannot be told apart. The comparison of the two formats is therefore not usable in either direction.
- 'A model does not reliably count what it drops' was not tested: my instruction showed the literal text '(N rules left out)', which was copied, and the code cut came after the count.
- 'The doubt is stated, and the decision does not use it' was not tested either: the question came after the decisions, and the answer was 'yes' for all 16 memories.
- What stands: this writer drops 132 of 336 rules (both arms, model and cut together; 71 of 168 in the plain arm, where the cut hit one chain in the first round) and turns none around.
