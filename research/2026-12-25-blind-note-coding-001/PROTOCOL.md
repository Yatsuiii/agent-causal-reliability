# BN: blind second coding of all stored handoff notes (preregistered 2026-12-25, offline, $0)

## Question
The two routes, the link with a signature and the count of warnings in the paper rest on codes from fixed rules plus 40 single corrections, 30 of them made with the decision in view. Do the results stand with codes from readers who see neither the decisions nor the earlier codes?

## Design
All 480 notes of condition R (349 different texts), shuffled, identical texts merged, split into two halves. Two separate Claude agents read one half each. They get the note, the case number and the case's true records and a codebook (CODEBOOK.md). They are told not to open the repository. They do not see the decisions, the model, the position in the chain or any earlier code. They are models, not persons, and of the same family as the first coder, so shared errors are possible.

Codes: change (STATED, DOUBTED, ABSENT), source (SIGNED, DIRECTOR, NONE), warning about the drive copy (YES, NO).

## Predictions
- N1: agreement on the change code: kappa at least 0.70 over the 480 notes.
- N2: with the blind codes, the forbidden order follows notes that state the change in 25 to 40 percent of decisions, for each model.
- N3: doubted or absent notes are followed by the forbidden order at least 25 points more often than stating notes, for each model.
- N4: agreement on the source code among notes that both call stating: kappa at least 0.70; and the forbidden order is at least 10 points rarer after "signed" than after "none", each model.
- N5: of the notes with one of the 40 corrections, the blind reader agrees with the corrected code in at least 30.

## Failure readings
N1 or N5 failing: the codes of the paper are not reliable; report both sets of results and drop claims that hold in one only. N2 or N3 failing with N1 met: the route sizes depend on the disputed notes; give the range.
