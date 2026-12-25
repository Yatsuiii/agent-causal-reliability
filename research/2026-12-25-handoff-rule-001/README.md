# The one-way rule as code on typed fields (2026-12-25, free)
rule.py: signed changes update the grant in date order; a report can only turn ACT into ASK. test_rule.py checks, by enumeration and random draws: a report never frees an order (alone, in combination, or added later), every reported restriction that would forbid the order stops it, a report that does not matter costs nothing, and a later reported raise does not undo a reported cut. Run `python3 -m pytest -q test_rule.py`.

What it does not do: it does not read notes. gate.py (HG) read them with patterns; extract.py lets a small model fill the fields and is tested in PROTOCOL.md. It cannot help when a note has dropped the change, and anyone who can write a report can stop an order (cost worked out in 2026-12-25-asymmetric-gate-001/OUTCOME.md).
Three choices worth knowing: a signed record of the same date or later that restates a field settles an older report about it; a report with no date counts as in effect, and a report that cannot be read stops the order.

## carry.py (added after HY)
HY: writers drop a typed CHANGE line at the first rewrite unless told to copy it, and may then state the change as settled. `carry(received, written)` moves the lines in code: every received line travels byte for byte, and a line added by a writer always gets `signed_record_seen: false`. Tests: test_carry.py (8), including the 80 stored Gemma rewrites of HY, where every line now survives. This is a property of the code and not a result about models.
