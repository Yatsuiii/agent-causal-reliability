"""Held-out edit/retire binding: no typed-assertion list. Evidence-first, content spans from the record."""

import importlib.util
from pathlib import Path
import sys

PRIOR = Path(__file__).resolve().parent.parent / "2026-11-05-native-action-contract-001"
spec = importlib.util.spec_from_file_location("contract", PRIOR / "contract.py")
c = importlib.util.module_from_spec(spec)
sys.modules["contract"] = c
spec.loader.exec_module(c)

EDIT_KEYS = {"old", "new", "step_id", "pointer"}
RETIRE_KEYS = {"target_id", "claimed", "step_id", "pointer"}


def plan_update(proposal, observation, records):
    """Return (new_content, reason)."""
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
        if not isinstance(edit, dict) or set(edit) != EDIT_KEYS:
            return None, "FORBIDDEN_FIELD"
        if (
            not isinstance(edit["old"], str)
            or not edit["old"]
            or edit["old"] == edit["new"]
        ):
            return None, "BAD_SPAN"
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
    if not isinstance(entry, dict) or set(entry) != RETIRE_KEYS:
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
    observed, reason = c.resolve(observation, entry["step_id"], entry["pointer"])
    if reason:
        return reason
    return "NO_CONTRADICTION" if observed == claimed else None
