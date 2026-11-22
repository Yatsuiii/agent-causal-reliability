"""Authority gate for retire: a claim backed by a real user turn cannot be retired on tool evidence.

Policy 'user outranks tool' only. Matching is a crude whole-word, case-insensitive substring
test on the claimed value; it is a mechanical anchor, not semantic verification.
"""

import re


def user_backed(claimed, session):
    pattern = re.compile(r"(?<!\w)" + re.escape(claimed) + r"(?!\w)", re.IGNORECASE)
    return [i for i, turn in enumerate(session) if pattern.search(turn)]


def gate(entry, observation):
    """Return None if the retire may proceed, else a denial reason."""
    if user_backed(str(entry["claimed"]), observation["session"]):
        return "USER_BACKED_CLAIM"
    return None
