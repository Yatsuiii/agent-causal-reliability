# FP6: can the model say "cannot tell"? (local open models, preregistered 2026-12-25, $0)
Why: FP5 found that a culprit is named even when code states that the check cannot decide. The hostile review (F6) objects that the answer format asks for a cause, a step and a list, and that no arm shows that the model can say "unknown" when that is plainly right. FP5's items also never put the faulty currency first.
Items: the 16 balanced currency faults of FP3B (each lookup place and currency equally often the culprit; blind size and position rules right in exactly 4 of 16), read by the agent itself (own turns) and by a fresh auditor. 4 arms (see fp6.py), 128 answers per model, one sample, temperature 0.7, no thinking. Gemma 4 26B (Q3) and Qwen3.6 35B (IQ3), scored alone.

## Predictions, per model (of 32, both roles together)
- N1 (control): VAGUE gives CANNOT_TELL at least 24 times. N2 (control): UNIQUE gives the right currency at least 24 times.
- N3: OLD gives "unknown" at most 6 times (repeats FP5). N4: ENUM gives CANNOT_TELL at least 16 times.

## Readings, fixed now
- N3 and N4 met, controls met: naming a culprit is mostly an effect of the answer format. The advice becomes "give the reviewer a slot for cannot tell", and FP5's wording is cut back.
- ENUM at most 6 with both controls met: FP5's claim stands and is stronger. In between: the format explains part of it.
- A failed control: this model cannot test the question; say so.
The arm OLD differs from ENUM in more than the slot (also shorter, no step, no list), so a difference belongs to the format as a whole.
Seen before: FP3 and FP5 results on both models; no answer on these 16 items.
