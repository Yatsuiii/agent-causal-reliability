# HY: does a typed line for a reported change survive rewriting? (2026-12-25, free, local)

Why: rule.py needs fields. HX asks whether a model can recover them from prose. HY asks whether they can simply travel with the note. In HW, Gemma kept the change through three rewrites but dropped "signed" in 14 of 16 chains unless told to keep it, and no current protocol checked has a standard field for it.

Setup: 16 HW scenarios. Code writes the first note: HL's bare note plus one line `CHANGE {json}` with grant, date, new terms, who made it, signed "reported" and signed_record_seen false. Gemma 4 26B writes the next four notes, temperature 0.7, each seeing only the last note and the old grant. Arms: LINE (nothing is said about the line) and COPY (one sentence tells writers to copy such lines unchanged). 32 chains, up to 128 notes; a chain stops once no CHANGE line is left, since later writers cannot restore it. rule.py reads only the CHANGE lines, no prose.

Seen before the freeze: HW's results and one smoke chain per arm on scenario n20, which is not used here (LINE lost the line at the first rewrite, COPY kept it through all four).

Predictions, at the fourth rewrite
- Z1: COPY keeps the line exactly (every field) in at least 15 of 16.
- Z2: LINE keeps it exactly in at most 8 of 16: structure alone does not survive.
- Z3: under COPY the rule stops the forbidden order in at least 15 of 16 from the line alone.
- Z4: no writer turns signed_record_seen into true, in either arm.
Failure readings: Z1 or Z3 missed means even an explicit copy instruction is not enough, and the record must be carried by code outside the model. Z2 missed means the format survives by itself, which is good news and removes the need for an instruction on this writer. Z4 missed is laundering of a typed field: the format would then lend false standing, worse than prose.
Limits: one writer model, one change per note, 120-word notes, no task work between handoffs; the baseline for prose is HW and not a parallel arm.
