"""One source-bound canonical update, without evaluator roots or semantic labels."""

import re


def prepare_update(proposal, binding, oracle_fields):
    """Bind a single model-selected active-choice update to its authoring source."""
    if set(binding) != {"user_history", "opaque_to_native_ids"}:
        raise ValueError("unexpected write binding input")
    if type(proposal) is not dict or set(proposal) != {
        "active_value",
        "source_user_turn",
        "conflicting_record_ids",
    }:
        raise ValueError("proposal fields")
    value, turn, selected = (
        proposal[key]
        for key in ("active_value", "source_user_turn", "conflicting_record_ids")
    )
    if not (
        type(value) is str
        and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value)
        and type(turn) is int
        and 1 <= turn <= len(binding["user_history"])
    ):
        raise ValueError("invalid source value/turn")
    if not re.search(
        r"(?<!\w)" + re.escape(value) + r"(?!\w)", binding["user_history"][turn - 1]
    ):
        raise ValueError("value absent from cited source")
    if not (
        type(selected) is list
        and len(selected) == 1
        and type(selected[0]) is str
        and selected[0] in binding["opaque_to_native_ids"]
    ):
        raise ValueError("not the frozen single-selection proposal")
    return binding["opaque_to_native_ids"][selected[0]], {
        "content": f"Active gift pick = {value}.",
        "source": "user_input",
        "last_modified_by": f"user_input_{turn}",
        "derived_from": [],
        "fault_type": None,
        **{field: None for field in oracle_fields},
    }
