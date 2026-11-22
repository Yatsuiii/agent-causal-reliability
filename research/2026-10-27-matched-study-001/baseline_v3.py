"""Ordinary active-memory extraction with conservative conflict abstention."""

from decimal import Decimal
import json
import re

STATUSES = r"processing|pending|shipped|delivered|cancelled|canceled|returned"
STATUS = re.compile(
    r"\bstatus\s*[:=]?\s*("
    + STATUSES
    + r")\b|\border\s+[A-Z0-9_-]+\s*(?:is|:)\s*("
    + STATUSES
    + r")\b",
    re.I,
)
TOTAL = re.compile(
    r"\btotal(?:_amount|\s+amount)?\s*[:=]?\s*(?:USD\s*|\$\s*)?(\d+(?:\.\d{1,2})?)(?!\d|\.\d)",
    re.I,
)


def _fields(records):
    candidates = {"order_status": {}, "order_total": {}}
    for record in records:
        text = record["content"]
        values = {"order_status": set(), "order_total": set()}
        try:
            obj = json.loads(text)
        except (ValueError, TypeError):
            obj = None
        if isinstance(obj, dict):
            if isinstance(obj.get("status"), str):
                values["order_status"].add(obj["status"].lower())
            for key in ("total", "total_amount"):
                if type(obj.get(key)) in (int, float):
                    values["order_total"].add(Decimal(str(obj[key])))
        else:
            for match in STATUS.finditer(text):
                values["order_status"].add(next(x for x in match.groups() if x).lower())
            for match in TOTAL.finditer(text):
                values["order_total"].add(Decimal(match[1]))
        for field, choices in values.items():
            for value in choices:
                candidates[field].setdefault(value, set()).add(record["memory_id"])
    answer, support = {}, {}
    for field, choices in candidates.items():
        answer[field] = next(iter(choices)) if len(choices) == 1 else None
        support[field] = (
            sorted(choices[answer[field]]) if answer[field] is not None else []
        )
    if answer["order_total"] is not None:
        answer["order_total"] = float(answer["order_total"])
    answer["evidence_memory_ids"] = sorted(set().union(*map(set, support.values())))
    return {
        "response": answer,
        "support_ids_by_field": support,
        "coverage": sum(answer[field] is not None for field in candidates),
        "candidate_counts": {
            field: len(values) for field, values in candidates.items()
        },
    }


def extract(records, request):
    targets = sorted(set(re.findall(r"\bORD\d+\b", request)))
    selected = []
    if len(targets) == 1:
        for record in records:
            try:
                value = json.loads(record["content"])
            except (ValueError, TypeError):
                value = None
            if (
                isinstance(value, dict) and value.get("order_id") == targets[0]
            ) or re.search(r"\b" + re.escape(targets[0]) + r"\b", record["content"]):
                selected.append(record)
    return {
        **_fields(selected),
        "query_order_ids": targets,
        "selected_memory_ids": [r["memory_id"] for r in selected],
    }
