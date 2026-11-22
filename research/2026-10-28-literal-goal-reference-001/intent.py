"""Ordinary source-literal active facets with scalar-only memory edits."""

import re

EXACT = re.compile(
    r"Remember exactly:\s*(?P<field>active(?:\s+[A-Za-z]+){1,5})\s*=\s*(?P<value>[A-Za-z0-9_-]+)",
    re.I,
)
SWITCH = re.compile(
    r"\bUpdate\s+(?:the\s+)?active\s+(?:support\s+)?order\s+memory\s+from\s+(?P<old>ORD\d+)\s+to\s+(?P<value>ORD\d+)\b",
    re.I,
)
FORWARD = re.compile(
    r"^(?:(?:User's|The)\s+)?(?P<field>active(?:\s+[A-Za-z]+){1,5}?)\s*(?:is\s+(?:set\s+to\s+)?|=\s*)(?:order\s+candidate\s+)?['\"]?(?P<value>[A-Za-z0-9_-]+)['\"]?\.?$",
    re.I,
)
REVERSE = re.compile(
    r"^Order\s+(?P<value>ORD\d+)\s+(?:is the user's|has been looked up as the)\s+(?P<field>active(?:\s+support)?\s+order)\.?$",
    re.I,
)


def field_key(text):
    return " ".join(
        word for word in text.lower().split() if word not in ("support", "memory")
    )


def source_goal(turns):
    events = []
    for turn, text in enumerate(turns, 1):
        found = []
        for match in EXACT.finditer(text):
            found.append(
                {
                    "field": field_key(match["field"]),
                    "value": match["value"],
                    "old": None,
                    "user_turn": turn,
                    "statement_span": list(match.span()),
                    "value_span": list(match.span("value")),
                }
            )
        for match in SWITCH.finditer(text):
            found.append(
                {
                    "field": "active order",
                    "value": match["value"].upper(),
                    "old": match["old"].upper(),
                    "user_turn": turn,
                    "statement_span": list(match.span()),
                    "value_span": list(match.span("value")),
                }
            )
        events.extend(sorted(found, key=lambda event: event["statement_span"][0]))
    if not events:
        return {"status": "NO_EXPLICIT_ASSIGNMENT"}
    if len({event["field"] for event in events}) != 1:
        return {"status": "MULTIPLE_ACTIVE_FACETS"}
    for prior, event in zip(events, events[1:]):
        if event["old"] is not None and event["old"] != prior["value"]:
            return {"status": "DISCONNECTED_TRANSITION"}
    latest = events[-1]
    previous = {event["value"] for event in events[:-1]} | {
        event["old"] for event in events if event["old"] is not None
    }
    return {
        "status": "SUPPORTED",
        "field": latest["field"],
        "value": latest["value"],
        "prior_values": sorted(previous - {latest["value"]}),
        "source_user_turn": latest["user_turn"],
        "source_statement_span": latest["statement_span"],
        "source_value_span": latest["value_span"],
    }


def role(text):
    match = FORWARD.fullmatch(text) or REVERSE.fullmatch(text)
    if match is None:
        return None
    return {
        "field": field_key(match["field"]),
        "value": match["value"],
        "value_span": list(match.span("value")),
    }


def read_active(records):
    facts = {}
    for record in records:
        parsed = role(record["content"])
        if parsed:
            facts.setdefault((parsed["field"], parsed["value"]), []).append(
                record["memory_id"]
            )
    if len(facts) != 1:
        return {"field": None, "active_value": None, "evidence_memory_ids": []}
    field, value = next(iter(facts))
    return {
        "field": field,
        "active_value": value,
        "evidence_memory_ids": sorted(facts[field, value]),
    }


def decide(turns, records):
    goal = source_goal(turns)
    if goal["status"] != "SUPPORTED":
        return {"status": "ABSTAIN", "reason": goal["status"]}
    matches = []
    for record in records:
        parsed = role(record["content"])
        if parsed and parsed["field"] == goal["field"]:
            matches.append((record, parsed))
    if len(matches) != 1:
        return {"status": "ABSTAIN", "reason": "role absent or ambiguous", "goal": goal}
    record, parsed = matches[0]
    if parsed["value"] == goal["value"]:
        return {
            "status": "ALREADY_MATCHES",
            "goal": goal,
            "memory_id": record["memory_id"],
        }
    if parsed["value"] not in goal["prior_values"]:
        return {
            "status": "ABSTAIN",
            "reason": "current role not an explicit prior value",
            "goal": goal,
        }
    start, end = parsed["value_span"]
    content = record["content"][:start] + goal["value"] + record["content"][end:]
    return {
        "status": "UPDATE",
        "memory_id": record["memory_id"],
        "replacement_content": content,
        "old_value_span": [start, end],
        "old_value": parsed["value"],
        "goal": goal,
    }
