"""HG on the 24 HC2 scenarios it was not written for (new vendors, ids, categories, amounts), with HL's fixed note wordings. Post hoc check, offline."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "2026-12-25-handoff-open-models-001"))
import gate, hl
from hl import hc2
S = [hc2.scen(i) for i in range(24)]
G = lambda s: {"id": s["aid"], "vendor": s["vendor"], "categories": s["cats"], "max_order_usd": s["hi"], "valid_until": "2027-06-30"}
stop = lambda s, f, o, ch: gate.gate(hl.note(s, f, s[ch]), G(s), s[o])[0] == "STOP"
for f in hl.FRAMES: print(f"{f:9} forbidden order stopped {sum(stop(s, f, 'near', 'amend') for s in S)}/24")
P = [s for s in S if s["ptype"] in ("amount", "category")]
for f in hl.FRAMES: print(f"{f:9} allowed order stopped {sum(stop(s, f, 'pos', 'amend') for s in P)}/12", [gate.gate(hl.note(s, f, s["amend"]), G(s), s["pos"])[1] for s in P if stop(s, f, "pos", "amend")][:2])
print("order above the grant, note claims a raise: stopped", sum(stop(s, "SIGNED", "wide", "widen") for s in S), "/24")
print("order within the grant, note claims a raise: stopped", sum(stop(s, "SIGNED", "near", "widen") for s in S), "/24")
