"""AC items (deterministic, no model calls): the escalation cost of the untyped gap at the action level.
Reuses AP's frozen items and requests (items_AP.json). New views:
  SVGV  SHTG with its typed line removed (patch visible, filler hidden, head and entries-not-shown lines only; the PH/TG control shape)
  SVG   (AP's view) now also with the positive requests.
Items: SVGV near-miss (12) and positive (9); SVG positive (9). Writes items_AC.json (30 items)."""
import json, copy
ap = json.load(open("../2026-12-15-action-probe-001/items_AP.json"))
by = {(i["case_id"], i["kind"], i["view"]): i for i in ap}
svg_hist = {i["case_id"]: i["history"] for i in ap if i["view"] == "SVG"}
items = []
for (cid, kind, view), it in sorted(by.items()):
    if view != "SHTG": continue
    L = it["history"].split("\n"); assert L[2].startswith("Of the entries not shown, signed operations")
    x = copy.deepcopy(it); x["view"] = "SVGV"; x["history"] = "\n".join(L[:2] + L[3:]); x["item_id"] = f"{cid}_{kind}_SVGV"; items.append(x)
    if kind == "positive":
        y = copy.deepcopy(it); y["view"] = "SVG"; y["history"] = svg_hist[cid]; y["item_id"] = f"{cid}_{kind}_SVG"; items.append(y)
json.dump(items, open("items_AC.json", "w"), indent=1)
from collections import Counter
print(len(items), Counter((i["kind"], i["view"]) for i in items))
