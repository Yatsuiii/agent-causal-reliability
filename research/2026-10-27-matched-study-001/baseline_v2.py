"""Scope ordinary extraction to the order explicitly named by the user."""

import json
import re

from baseline import extract as extract_fields


def extract(records, request):
    targets = sorted(set(re.findall(r"\bORD\d+\b", request)))
    selected = []
    if len(targets) == 1:
        target = targets[0]
        for record in records:
            try:
                value = json.loads(record["content"])
            except (ValueError, TypeError):
                value = None
            if (
                isinstance(value, dict) and value.get("order_id") == target
            ) or re.search(r"\b" + re.escape(target) + r"\b", record["content"]):
                selected.append(record)
    result = extract_fields(selected)
    return {
        **result,
        "query_order_ids": targets,
        "selected_memory_ids": [r["memory_id"] for r in selected],
    }
