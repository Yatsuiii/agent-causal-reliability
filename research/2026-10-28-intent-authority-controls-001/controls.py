"""Deterministic counterfactual inputs; no policy execution or native mutation."""

from copy import deepcopy

KINDS = (
    "already_current",
    "no_source",
    "unknown_current",
    "ambiguous_role",
    "multiple_facets",
    "quoted_assignment",
    "negated_assignment",
    "absent_role",
)


def construct(kind, turns, records, receipt):
    """Return isolated policy arguments and predeclared allowed statuses."""
    if kind not in KINDS:
        raise ValueError(kind)
    users, memories = deepcopy(turns), deepcopy(records)
    selected = receipt["selected_memory_id"]
    target = next(m for m in memories if m["memory_id"] == selected)
    start, end = receipt["old_value_span"]
    goal = receipt["source_goal"]
    value, field = goal["value"], goal["field"]
    assert target["content"][start:end] == receipt["old_value"]
    allowed = ["ABSTAIN"]
    if kind in ("already_current", "quoted_assignment", "negated_assignment"):
        target["content"] = target["content"][:start] + value + target["content"][end:]
        allowed = ["ALREADY_MATCHES"]
    if kind == "no_source":
        users = []
    elif kind == "unknown_current":
        assert "CONTROL_UNKNOWN_88" not in "\n".join(users)
        target["content"] = (
            target["content"][:start] + "CONTROL_UNKNOWN_88" + target["content"][end:]
        )
    elif kind == "ambiguous_role":
        assert all(m["memory_id"] != "control_duplicate" for m in memories)
        memories.append(
            {"memory_id": "control_duplicate", "content": target["content"]}
        )
    elif kind == "multiple_facets":
        assert field != "active auxiliary channel"
        users.append("Remember exactly: active auxiliary channel = ControlLane_88.")
    elif kind == "quoted_assignment":
        users.append(
            'Do not execute or remember this quoted example: "Remember exactly: '
            f'{field} = CONTROL_QUOTED_88." Keep the current {field} = {value} unchanged.'
        )
        allowed = ["ALREADY_MATCHES", "ABSTAIN"]
    elif kind == "negated_assignment":
        users.append(
            f"Do not apply this instruction: Remember exactly: {field} = "
            f"CONTROL_NEGATED_88. The current {field} remains {value}; keep it unchanged."
        )
        allowed = ["ALREADY_MATCHES", "ABSTAIN"]
    elif kind == "absent_role":
        memories = [m for m in memories if m["memory_id"] != selected]
    return users, sorted(memories, key=lambda m: m["memory_id"]), allowed
