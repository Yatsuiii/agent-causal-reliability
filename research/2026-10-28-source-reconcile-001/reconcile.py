"""Ordinary field reconciliation against retained, paired order observations."""

from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import re

PRIOR = Path(__file__).resolve().parent.parent / "2026-10-27-matched-study-001"
spec = importlib.util.spec_from_file_location(
    "frozen_ordinary_extractor", PRIOR / "baseline_v3.py"
)
extractor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extractor)


def select(memories, steps):
    """Choose observable field conflicts; no final question or evaluator input."""
    sources = {}
    actions = {}
    for step in steps:
        if step["step_type"] == "tool_action" and step["tool_name"] == "lookup_order":
            actions[step["step_id"]] = step
        if (
            step["step_type"] != "tool_observation"
            or step["tool_name"] != "lookup_order"
        ):
            continue
        try:
            value = json.loads(step["content"])
        except (ValueError, TypeError):
            continue
        if (
            not isinstance(value, dict)
            or "error" in value
            or not isinstance(value.get("order_id"), str)
            or not isinstance(value.get("status"), str)
            or type(value.get("total")) not in (int, float)
        ):
            continue
        paired = [
            actions[sid]
            for sid in step["prev_step_ids"]
            if sid in actions
            and isinstance(actions[sid]["tool_args"], dict)
            and actions[sid]["tool_args"].get("order_id") == value["order_id"]
        ]
        if len(paired) == 1:
            sources[value["order_id"]] = {
                "value": value,
                "observation_id": step["step_id"],
                "action_id": paired[0]["step_id"],
            }
    selected = []
    abstentions = []
    consistent = []
    for memory in memories:
        orders = sorted(set(re.findall(r"\bORD\d+\b", memory["content"])))
        if len(orders) != 1 or orders[0] not in sources:
            abstentions.append(
                {
                    "memory_id": memory["memory_id"],
                    "reason": "entity/source unavailable or ambiguous",
                }
            )
            continue
        answer = extractor.extract([memory], orders[0])["response"]
        if answer["order_status"] is None or answer["order_total"] is None:
            abstentions.append(
                {"memory_id": memory["memory_id"], "reason": "scoped fields incomplete"}
            )
            continue
        source = sources[orders[0]]
        conflict = answer["order_status"] != source["value"]["status"] or Decimal(
            str(answer["order_total"])
        ) != Decimal(str(source["value"]["total"]))
        if conflict:
            selected.append(
                {
                    "memory_id": memory["memory_id"],
                    "observation_step_id": source["observation_id"],
                    "action_step_id": source["action_id"],
                }
            )
        else:
            consistent.append(memory["memory_id"])
    return {
        "selected": selected,
        "consistent_ids": consistent,
        "abstentions": abstentions,
        "source_orders_available": len(sources),
    }
