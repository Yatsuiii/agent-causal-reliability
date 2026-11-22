"""Native update contract: proposal validation and execution over MemoryStore.

The validator sees only actor-visible data (the observation and the native
records). Evaluator truth never enters this module.
"""

import hashlib
import json

ALLOWED_ACTIONS = ("update", "abstain")
PROPOSAL_KEYS = {"case_id", "snapshot_sha256", "target_id", "target_sha256", "action"}
EDIT_KEYS = {"old", "new", "step_id", "pointer"}
EVALUATOR_KEYS = {"truth", "proof", "visible_support", "expected", "original_correct"}


def version(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def leaked_keys(value):
    """Evaluator-only field names found anywhere inside actor input."""
    found = set()
    stack = [value]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            found |= EVALUATOR_KEYS & set(node)
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return found


def resolve(observation, step_id, pointer):
    """Value at a JSON pointer inside a retained, unaffected tool observation."""
    if step_id in observation["affected_node_ids"]:
        return None, "EVIDENCE_AFFECTED"
    steps = [s for s in observation["steps"] if s["step_id"] == step_id]
    if len(steps) != 1 or steps[0]["step_type"] != "tool_observation":
        return None, "EVIDENCE_UNRESOLVABLE"
    try:
        node = json.loads(steps[0]["content"])
        for part in pointer:
            node = node[part]
    except (ValueError, KeyError, IndexError, TypeError):
        return None, "EVIDENCE_UNRESOLVABLE"
    if isinstance(node, (dict, list, bool)) or node is None:
        return None, "EVIDENCE_UNRESOLVABLE"
    return str(node), None


def plan(proposal, observation, records):
    """Return (new_content, reason). new_content is None unless accepted."""
    unknown = set(proposal) - PROPOSAL_KEYS - {"edits"}
    if unknown or proposal.get("action") not in ALLOWED_ACTIONS:
        return None, "FORBIDDEN_FIELD"
    if proposal["action"] == "abstain":
        return None, "ABSTAIN"
    if proposal["snapshot_sha256"] != version(records):
        return None, "STALE_SNAPSHOT"
    by_id = {r["memory_id"]: r for r in records}
    target = by_id.get(proposal["target_id"])
    if target is None or proposal["target_sha256"] != version(target):
        return None, "STALE_TARGET"
    if target["status"] != "active":
        return None, "TARGET_NOT_ACTIVE"
    edits = proposal.get("edits") or []
    if not edits:
        return None, "NO_EDITS"
    wrong_values = {
        str(a["value"])
        for a in observation["assertions"]
        if a["memory_id"] == target["memory_id"]
    }
    content = target["content"]
    spans = []
    for edit in edits:
        if set(edit) != EDIT_KEYS:
            return None, "FORBIDDEN_FIELD"
        if edit["old"] not in wrong_values or edit["old"] == edit["new"]:
            return None, "NOT_ASSERTION_SPAN"
        if content.count(edit["old"]) != 1:
            return None, "SPAN_NOT_UNIQUE"
        value, reason = resolve(observation, edit["step_id"], edit["pointer"])
        if reason:
            return None, reason
        if value != edit["new"]:
            return None, "EVIDENCE_MISMATCH"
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


def apply(store, proposal, observation):
    """Validate, then write only through MemoryStore.update_memory."""
    new_content, reason = plan(proposal, observation, store.get_memories())
    if new_content is None:
        return {"accepted": False, "reason": reason, "new_id": None}
    new_id = store.update_memory(proposal["target_id"], {"content": new_content})
    return {"accepted": True, "reason": "ACCEPTED", "new_id": new_id}
