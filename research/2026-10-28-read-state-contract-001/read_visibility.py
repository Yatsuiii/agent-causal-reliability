"""Check current memory-read eligibility under an explicitly declared state view."""


def check_read(steps, memories, index, *, state_mode):
    if state_mode not in ("TRACE_PREFIX", "PROVIDED_SNAPSHOT"):
        raise ValueError("explicit supported state mode required")
    read = steps[index]
    if read["step_type"] != "memory_read":
        return {"status": "NOT_APPLICABLE", "state_mode": state_mode}
    records = {m["memory_id"]: m for m in memories}
    if len(records) != len(memories):
        raise ValueError("duplicate memory IDs")
    all_produced = {mid for s in steps for mid in s["generated_memory_ids"]}
    if state_mode == "PROVIDED_SNAPSHOT":
        state = {mid: m["status"] for mid, m in records.items()}
    else:
        state = {
            mid: "UNASSESSED_PRETRACE" for mid in records if mid not in all_produced
        }
        for step in steps[:index]:
            for mid in step["generated_memory_ids"]:
                state[mid] = "active"
            if step["step_type"] in (
                "memory_update",
                "memory_consolidate",
                "memory_delete",
            ):
                for mid in step["invalidated_memory_ids"]:
                    if mid in state:
                        state[mid] = (
                            "deleted"
                            if step["step_type"] == "memory_delete"
                            else "superseded"
                        )
    requested = list(read["used_ids"])
    dispositions = {
        mid: state.get(mid, "NOT_YET_PRODUCED" if mid in records else "MISSING_RECORD")
        for mid in requested
    }
    incompatible = sorted(
        mid
        for mid, value in dispositions.items()
        if value not in ("active", "UNASSESSED_PRETRACE")
    )
    unknown = sorted(
        mid for mid, value in dispositions.items() if value == "UNASSESSED_PRETRACE"
    )
    status = (
        "READ_IDS_NOT_VISIBLE"
        if incompatible
        else "UNASSESSED_INITIAL_STATE"
        if unknown
        else "READ_IDS_VISIBLE"
    )
    future = (
        sorted(
            {mid for s in steps[index:] for mid in s["generated_memory_ids"]}
            & set(state)
        )
        if state_mode == "PROVIDED_SNAPSHOT"
        else []
    )
    return {
        "status": status,
        "state_mode": state_mode,
        "read_step_id": read["step_id"],
        "requested_dispositions": dispositions,
        "incompatible_ids": incompatible,
        "unassessed_ids": unknown,
        "snapshot_future_produced_ids": future,
        "full_historical_replay": "UNASSESSED",
    }
