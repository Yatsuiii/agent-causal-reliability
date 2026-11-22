# Pre-registration punctuation correction

The first source-construction invocation reached its contrast-value check but the
v2 baseline returned null for a sentence-final monetary value. Its original regex
disallowed a period after decimal cents. The driver attempted Decimal(None) and
raised InvalidOperation. No source-check artifact, registration, native inference
claim or response existed. The failed RAM-only source-copy update was discarded.

Preserve original baseline.py, baseline_v2.py and both earlier freezes unchanged.
baseline_v3.py keeps explicit user-order scoping and the same field recognizers,
but rejects a decimal continuation only when a dot is followed by another digit.
Sentence punctuation now succeeds; three-decimal/incomplete values abstain. Tests
use separate fixture order/value examples. This is exposed-source baseline
engineering before model answers; neither blind development nor held-out evidence.
V1/v2 outputs remain reported alongside primary v3. No further selected-case
baseline tuning is allowed after this freeze. Study fields/case/limits unchanged.
