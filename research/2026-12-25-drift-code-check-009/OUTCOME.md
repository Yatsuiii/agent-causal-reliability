# CC2 outcome (2026-12-25; offline, stored WD runs, $0)

U1, U2 and U4 met. U3 not met as worded: T misses the 21 invented warehouses and service codes but does flag 6 guessed prices and 1 guessed field name. All four were close to certain, see PROTOCOL.md; the numbers are the result. U4's second half was counted (how many shipments carry an info line) and not run line by line.

| wrong shipments flagged | Spark (97) | Ember (78) | right ones flagged |
|---|---|---|---|
| V: every sent value is in the confirmation | 26 | 20 | 0/590 |
| S: status equals the recorded normal | 68 | 38 | 0/590 |
| V or S (CC's check) | 68 | 38 | 0/590 |
| T: the message, without the sent values, is one that normal runs have shown | 97 | 57 | 0/590 |

## Corrections to CC
- Ember has 78 wrong shipments, not 57: 21 more carry an invented value (warehouse, service code) that the tool confirmed as normal. CC counted them as right. So CC's check flags 38 of 78 for Ember (49 percent), not 38 of 57. Spark stays at 68 of 97. Together 106 of 175, about 6 in 10 and not 7 in 10. False alarms are 0 of 590, not 0 of 611.
- The value comparison adds nothing here: every shipment that V flags is flagged by S. WDP5's advice 'compare sent and confirmed values, it is one line of code' is therefore not supported by the WD runs. What works there is a record of what a normal message looks like.

## What the pattern rule adds
- One learned sentence is enough. T flags all 97 for Spark and 57 of 78 for Ember, among them all price cases (17 and 17, of which CC missed 15 and 15; 6 of Ember's are guessed prices) and the odd service label (14 and 4, all missed by CC). It does not know what drifted.
- The 21 that T misses are all of the invented kind: the message is normal in every word. They come from 5 Ember episodes. T cannot see them because it ignores what was sent. A list of values known from normal runs would flag them, but also every correct new value (the new warehouse, the new code). So the source has to be looked up, or the tool has to refuse unknown values.
- Stop at the first flag (replay): wrong shipments go from 97 to 33 (Spark) and 78 to 25 (Ember), against 54 and 41 with S. The first wrong one always goes out. The price: 97 and 73 right shipments would wait too, 78 and 63 with S.
- The false alarm price sits in new harmless lines. 63 of 380 and 64 of 385 shipments carry one of two '(info: ...)' lines. With those lines known there is no false alarm. A line seen for the first time is always flagged, so the owner of the tool must supply the list of normal messages, or a person clears each new one once.

## Reading
An unknown message is a cheap and broad sign that the world has moved: it needs no theory of what may drift. It is the closed world reading that C9 warns about, used on the safe side: 'not known as normal' leads to a stop and never to an approval. Outcome Monitors (2608.19303) learns such contracts from clean runs and reports 79.6 percent of silent faults at 1.39 percent false alarms on real workflows (author-reported), so the idea is theirs; ours is the split of what is left over, which is entirely invented values that the tool repeats.

## Limits
The 'right' class holds for every required field, but it includes 18 shipments that sent several weight fields at once and 8 that were a second creation of an order already sent wrongly. 0 of 590 false alarms is close to guaranteed, because the tool has one fixed normal sentence. The freeze commit and the outcome are seconds apart, since the script runs in a second.
My own symptom texts, one tool, one normal sentence. Real tools have more message forms, and 100 percent will not carry over. VERIFIED for the counts on stored runs, SPECULATION for real tools.
