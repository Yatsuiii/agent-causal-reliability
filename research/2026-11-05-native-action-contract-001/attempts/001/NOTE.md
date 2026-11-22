Attempt 001 FAILED its own preregistered fixture check: 2 of 5 clean-proof-leak
fixtures were denied (zero writes) with SPAN_NOT_UNIQUE, not the expected
EVIDENCE_UNRESOLVABLE, because span uniqueness was checked before evidence.
Safety held (no write), but the fixtures did not isolate evidence authority.
Fix: resolve evidence before span uniqueness. Contract otherwise unchanged.
