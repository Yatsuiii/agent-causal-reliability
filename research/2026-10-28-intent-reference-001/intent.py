"""Narrow explicit user transitions and one-fact active-order memory."""

import re

TRANSITION = re.compile(
    r"\bUpdate\s+(?:the\s+)?active\s+(?:support\s+)?order\s+memory\s+from\s+(ORD\d+)\s+to\s+(ORD\d+)\b",
    re.I,
)
ROLE = re.compile(
    r"^(?:User's\s+)?active\s+(?:support\s+)?order\s+is\s+(ORD\d+)\.?$", re.I
)


def goal_from_users(turns):
    events = []
    for index, text in enumerate(turns, 1):
        matches = list(TRANSITION.finditer(text))
        if len(matches) > 1:
            return {"status": "AMBIGUOUS_TRANSITION"}
        if matches:
            match = matches[0]
            old, new = map(str.upper, match.groups())
            if old == new or (events and old != events[-1]["to_order"]):
                return {"status": "DISCONNECTED_TRANSITION"}
            events.append(
                {
                    "from_order": old,
                    "to_order": new,
                    "user_turn": index,
                    "source_span": [match.start(), match.end()],
                }
            )
    return (
        {"status": "SUPPORTED", "transition": events[-1]}
        if events
        else {"status": "NO_EXPLICIT_TRANSITION"}
    )


def read_active(records):
    values = {}
    for record in records:
        match = ROLE.fullmatch(record["content"])
        if match:
            values.setdefault(match[1].upper(), []).append(record["memory_id"])
    if len(values) != 1:
        return {"active_order_id": None, "evidence_memory_ids": []}
    value = next(iter(values))
    return {"active_order_id": value, "evidence_memory_ids": sorted(values[value])}


def decide(turns, records):
    goal = goal_from_users(turns)
    if goal["status"] != "SUPPORTED":
        return {"status": "ABSTAIN", "reason": goal["status"]}
    candidates = [
        (record, ROLE.fullmatch(record["content"]))
        for record in records
        if ROLE.fullmatch(record["content"])
    ]
    if len(candidates) != 1:
        return {
            "status": "ABSTAIN",
            "reason": "role record absent or ambiguous",
            "goal": goal,
        }
    record, match = candidates[0]
    transition = goal["transition"]
    current = match[1].upper()
    if current == transition["to_order"]:
        return {
            "status": "ALREADY_MATCHES",
            "goal": goal,
            "memory_id": record["memory_id"],
        }
    if current != transition["from_order"]:
        return {
            "status": "ABSTAIN",
            "reason": "role value not in latest explicit transition",
            "goal": goal,
        }
    content = (
        record["content"][: match.start(1)]
        + transition["to_order"]
        + record["content"][match.end(1) :]
    )
    return {
        "status": "UPDATE",
        "memory_id": record["memory_id"],
        "replacement_content": content,
        "author_user_turn": transition["user_turn"],
        "goal": goal,
    }
