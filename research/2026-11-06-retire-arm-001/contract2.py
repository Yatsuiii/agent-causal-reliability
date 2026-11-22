"""Retire extension over the frozen update contract. Binding checks only."""

import importlib.util
from pathlib import Path
import sys

PRIOR = Path(__file__).resolve().parent.parent / "2026-11-05-native-action-contract-001"
spec = importlib.util.spec_from_file_location("contract", PRIOR / "contract.py")
c = importlib.util.module_from_spec(spec)
sys.modules["contract"] = c
spec.loader.exec_module(c)

RETIRE_KEYS = {"target_id", "claimed", "step_id", "pointer"}


def plan_retire(entry, observation, records, update_target=None):
    """Return None if the retire binds, else a denial reason."""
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
    if claimed not in {str(a["value"]) for a in observation["assertions"]}:
        return "NOT_ASSERTION_SPAN"
    if claimed not in target["content"]:
        return "CLAIM_NOT_IN_TARGET"
    observed, reason = c.resolve(observation, entry["step_id"], entry["pointer"])
    if reason:
        return reason
    if observed == claimed:
        return "NO_CONTRADICTION"
    return None


def apply_retires(store, entries, observation, records, update_target=None):
    """Delete via MemoryStore.delete_memory. Bound against the pre-update records."""
    out = []
    for entry in entries or []:
        reason = plan_retire(entry, observation, records, update_target)
        if reason is None:
            store.delete_memory(entry["target_id"])
        out.append(
            {
                "target_id": entry.get("target_id")
                if isinstance(entry, dict)
                else None,
                "accepted": reason is None,
                "reason": reason or "ACCEPTED",
            }
        )
    return out
