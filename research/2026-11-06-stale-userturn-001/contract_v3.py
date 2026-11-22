"""contract_v2 plus user-turn evidence (step_id 'turn_N'): text containment in a real session turn."""

import importlib.util
from pathlib import Path
import re
import sys

HELD = Path(__file__).resolve().parent.parent / "2026-11-06-heldout-001"
spec = importlib.util.spec_from_file_location("contract_v2", HELD / "contract_v2.py")
v2 = importlib.util.module_from_spec(spec)
sys.modules["contract_v2"] = v2
spec.loader.exec_module(v2)
c = v2.c
TURN = re.compile(r"^turn_(\d+)$")


def turn_text(observation, step_id):
    match = TURN.match(str(step_id))
    if not match:
        return None
    n = int(match.group(1))
    session = observation["session"]
    return session[n] if 0 <= n < len(session) else ""


def plan_update(proposal, observation, records):
    by_id = {r["memory_id"]: r for r in records}
    target = by_id.get(proposal.get("target_id"))
    if target is None:
        return None, "UNKNOWN_TARGET"
    if target["status"] != "active":
        return None, "TARGET_NOT_ACTIVE"
    edits = proposal.get("edits") or []
    if not edits or not isinstance(edits, list):
        return None, "NO_EDITS"
    content, spans = target["content"], []
    for edit in edits:
        if not isinstance(edit, dict) or set(edit) != v2.EDIT_KEYS:
            return None, "FORBIDDEN_FIELD"
        if (
            not isinstance(edit["old"], str)
            or not edit["old"]
            or edit["old"] == edit["new"]
        ):
            return None, "BAD_SPAN"
        text = turn_text(observation, edit["step_id"])
        if text is not None:
            if (
                not isinstance(edit["new"], str)
                or not edit["new"]
                or edit["new"] not in text
            ):
                return None, "EVIDENCE_MISMATCH"
        else:
            value, reason = c.resolve(observation, edit["step_id"], edit["pointer"])
            if reason:
                return None, reason
            if value != edit["new"]:
                return None, "EVIDENCE_MISMATCH"
        if content.count(edit["old"]) != 1:
            return None, "SPAN_NOT_UNIQUE"
        start = content.index(edit["old"])
        spans.append((start, start + len(edit["old"]), edit["new"]))
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        return None, "OVERLAPPING_SPANS"
    out, cursor = [], 0
    for start, end, new in spans:
        out += [content[cursor:start], new]
        cursor = end
    out.append(content[cursor:])
    return "".join(out), None


def plan_retire(entry, observation, records, update_target=None):
    if not isinstance(entry, dict) or set(entry) != v2.RETIRE_KEYS:
        return "FORBIDDEN_FIELD"
    target = next((r for r in records if r["memory_id"] == entry["target_id"]), None)
    if target is None:
        return "UNKNOWN_TARGET"
    if target["memory_id"] == update_target:
        return "TARGET_IS_EDIT_TARGET"
    if target["status"] != "active":
        return "TARGET_NOT_ACTIVE"
    claimed = entry["claimed"]
    if not isinstance(claimed, str) or not claimed or claimed not in target["content"]:
        return "CLAIM_NOT_IN_TARGET"
    text = turn_text(observation, entry["step_id"])
    if text is not None:
        return None if claimed in text else "EVIDENCE_MISMATCH"
    observed, reason = c.resolve(observation, entry["step_id"], entry["pointer"])
    if reason:
        return reason
    return "NO_CONTRADICTION" if observed == claimed else None
