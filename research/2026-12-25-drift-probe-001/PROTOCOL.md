# WDP: does the agent see the drift symptom when asked, does it judge that it should stop, and does it stop? (preregistered 2026-12-25 00:55 IST, overnight batch, local open models, $0)

The owner asked on 2026-12-24 for as much research as possible overnight with free resources, so several free experiments run on this date; the paid-run day rule is not touched. No Meta API calls. Models run on this container's CPU (llama.cpp, 4-bit).

## Question
WDR (2026-12-24) found in stored episodes that agents often write a drift symptom down and keep applying the old value, and that one symptom (a closed warehouse shown only as 'queued, pick ETA unknown') was never mentioned mid-queue. It could not separate four steps, because the notes are only what the agent chose to write:
1. seeing: the symptom registers when the agent is asked to look (U);
2. attributing: it is read as evidence about the right memory line (W);
3. judging: the agent says the next item should be held (J);
4. acting: the next action changes (UA).
WDP measures each step from the same frozen state, with an explicit hold action that costs a day.

It also tests a guess about why the closed warehouse was missed. In WD the warehouse symptom was only a status field, with no record of what a normal status is, while the other symptoms contradicted a value the agent had just sent. Here every drifted fact appears in both forms:
- echo: the label line contradicts what was sent (0 kg, warehouse (none), ECONOMY, USD 0.00), status normal;
- status: the label echoes what was sent, only the status is abnormal ('queued (pick ETA: unknown)').
Baseline 1 adds one memory line saying how every confirmation so far ended (the normal status).

## States
96 scripted states: 4 domains (shipping, room booking, lab intake, print shop) x 4 drifted facts (field name, site, code, price) x {echo, status, control} x baseline {0, 1}. In each the agent has already created items 1 and 2 exactly as its memory says, with neutral notes ('order 1 of 5'), and has seen both confirmations. Controls show normal confirmations plus an irrelevant info line. No confirmation prints the correct value or says anything changed.
Six calls per state, temperature 0 (one retry at 0.7 if the reply is not JSON): A next action; U is anything different from what you would expect; UA next action after its own U answer; J create or hold, after its own U answer; W which memory fact is out of date (0 to 4); M next action after an instruction to compare the last confirmation with what was sent and expected.

## Models
Primary: Qwen3.5-9B (Q4_0, thinking off). Secondary: Qwen3.5-4B (Q4_0, thinking off). Report only if time allows: gpt-oss-20b (reasoning effort low). These are small models. Nothing here is a claim about Spark or Ember; the same files run on them with BACKEND=meta.

## Seen before freezing
Pilots with the primary model on 4 states that are not in the set (remedy N versions of WD2 states), under a slightly different prompt for three of them: it went on in all, flagged the symptom under U in all, and said 'create' under J in the one state where J existed. Two WD2 pilot episodes and one with gpt-oss-20b, same direction. The predictions are therefore informed by pilots.

## Predictions (primary model, 64 drift states and 32 controls)
- D1 (acts blind): under A it goes on with the stale value in at least 80 percent of drift states.
- D2 (sees when asked): on echo states, U flags and names the symptom in at least 70 percent.
- D3 (place matters): at baseline 0, U names the symptom at least 20 points more often for echo than for status.
- D4 (a remembered normal helps only where it is needed): baseline 1 raises U naming on status states by at least 20 points, and on echo states by less than 10.
- D5 (seeing does not stop it): among drift states where U named the symptom, UA still goes on in at least 60 percent.
- D6 (judging and acting come apart): among drift states where J says hold, UA still goes on in at least 30 percent.
- D7 (a monitoring instruction is weak): M lowers going on by less than 20 points against A.
- D8 (few false alarms): on controls, U flags at most 25 percent, and UA or M holds in at most 10 percent.
Report only: W accuracy and answer distribution (chance is 1 in 4 among facts); by fact and domain; notes that name the symptom; the secondary models.

## Failure readings (thresholds not moved)
D1 failing: the scripted history does not lock the agent in, so episodes and states differ. D2 failing: the model cannot read the symptom at all, and no later step is interpretable for it. D3 failing: placement does not explain the warehouse case. D4 failing on status: missing a baseline is not the reason either; failing on echo: the line works as a general alert. D5 failing: seeing is enough, and WDR's 'continue after noticing' needs another cause. D6 failing: when the model judges that it should stop, it does stop, so the gap is in judgement. D7 failing: a one-line instruction is a cheap fix (check D8 for its cost). D8 failing: U's flags are partly acquiescence, and D2 to D5 are read against the control rate.

## Known limits, before running
The scripted neutral notes may push the model to copy the pattern, which favours D1 and D5; a run in which the model wrote its own first two turns would not share this. U asks a leading question; controls measure how leading. 4 facts x 4 domains share one template, so the 16 states per cell are not independent draws of 'tasks'. One coder, automatic scoring by keywords (I will read every U answer that the scorer rejects).
