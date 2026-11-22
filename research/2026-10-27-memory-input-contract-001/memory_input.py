"""Pure trace-memory-closure/1 check; a pass never authorizes historical replay."""

CONTRACT = "trace-memory-closure/1"
FIELDS = ("used_ids", "generated_memory_ids", "invalidated_memory_ids")


def check_input(task_id, steps, memories):
    """Check one stable task packet without repair, source lookup or mutation.

    Only identities, memory content presence/type and the three trace reference
    lists are inspected. Non-memory used_ids and other provenance fields are
    outside this contract. Duplicate/malformed input has no partial closure score.
    """
    errors = []

    def error(code, collection=None, record_index=None, field=None, identifier=None):
        item = {"code": code}
        for key, value in (
            ("collection", collection),
            ("record_index", record_index),
            ("field", field),
            ("identifier", identifier),
        ):
            if value is not None:
                item[key] = value
        errors.append(item)

    if not isinstance(task_id, str) or not task_id.strip():
        error("INVALID_TASK_ID")
    reference_rows = []
    memory_ids = set()
    for name, rows, id_field, prefix in (
        ("steps", steps, "step_id", "s_"),
        ("memories", memories, "memory_id", "m_"),
    ):
        if not isinstance(rows, list):
            error("EXPECTED_RECORD_LIST", name)
            continue
        seen = set()
        for position, row in enumerate(rows):
            if not isinstance(row, dict):
                error("EXPECTED_RECORD_OBJECT", name, position)
                continue
            identifier = row.get(id_field)
            valid_id = (
                isinstance(identifier, str)
                and identifier.startswith(prefix)
                and len(identifier) > len(prefix)
            )
            if not valid_id:
                error("INVALID_RECORD_ID", name, position, id_field)
            elif identifier in seen:
                error("DUPLICATE_RECORD_ID", name, position, id_field, identifier)
            else:
                seen.add(identifier)
            if row.get("task_id") != task_id:
                error("TASK_ID_MISMATCH", name, position, "task_id")
            if name == "memories":
                if valid_id:
                    memory_ids.add(identifier)
                if not isinstance(row.get("content"), str):
                    error(
                        "MISSING_OR_INVALID_MEMORY_CONTENT", name, position, "content"
                    )
                continue
            for field in FIELDS:
                refs = row.get(field)
                if not isinstance(refs, list):
                    error("MISSING_OR_INVALID_REFERENCE_LIST", name, position, field)
                    continue
                for offset, value in enumerate(refs):
                    if not isinstance(value, str) or not value:
                        error("INVALID_REFERENCE_ID", name, position, field)
                    elif field != "used_ids" and (
                        not value.startswith("m_") or len(value) <= 2
                    ):
                        error("EXPECTED_MEMORY_REFERENCE", name, position, field, value)
                    elif value == "m_":
                        error("INVALID_REFERENCE_ID", name, position, field)
                    else:
                        reference_rows.append(
                            {
                                "step_id": identifier,
                                "field": field,
                                "reference_index": offset,
                                "memory_id": value,
                            }
                        )
    result = {
        "contract": CONTRACT,
        "task_id": task_id,
        "errors": errors,
        "historical_state": "UNASSESSED",
        "semantic_support": "UNASSESSED",
        "replay_admission": "UNASSESSED",
        "unresolved": None,
        "counts": {
            "step_records": len(steps) if isinstance(steps, list) else None,
            "memory_records": len(memories) if isinstance(memories, list) else None,
            "memory_reference_occurrences": None,
            "unchecked_nonmemory_used_occurrences": None,
            "unresolved_occurrences": None,
        },
    }
    if errors:
        result.update(status="INVALID_INPUT", may_continue_to_other_checks=False)
        return result
    memory_refs = [ref for ref in reference_rows if ref["memory_id"].startswith("m_")]
    missing = [ref for ref in memory_refs if ref["memory_id"] not in memory_ids]
    result["counts"].update(
        memory_reference_occurrences=len(memory_refs),
        unchecked_nonmemory_used_occurrences=len(reference_rows) - len(memory_refs),
        unresolved_occurrences=len(missing),
    )
    result.update(
        status="UNRESOLVED_MEMORY_REFERENCES"
        if missing
        else "MEMORY_REFERENCES_CLOSED",
        may_continue_to_other_checks=not missing,
        unresolved=missing,
    )
    return result
