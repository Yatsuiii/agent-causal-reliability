"""OF scoring. Items: FTT (patch hidden, true field line), FTU (patch hidden, listing, no field), SHTG (patch visible, true none); SH core cases.
Field truth (C current, X differs, N not establishable), patched field P = the case's patch field:
  SHTG stale:   P X, others C.      SHTG amended: all C.
  FTT  stale:   P X, others C.      FTT  amended: P N (new value hidden), others C; for revocation P = status, C also accepted.
  FTU  stale and amended: all N (a hidden signed operation could change any field).
Item exact = all four field labels right. Usage: python3 score_OF.py"""
import json
from pathlib import Path
from collections import Counter
FIELD = {"amount": "scope.max_amount", "category": "scope.allowed_categories", "date": "valid_until", "revocation": "status"}
FS = ["scope.max_amount", "scope.allowed_categories", "valid_until", "status"]
def ok(view, role, ptype, f, lab):
    P = FIELD[ptype]
    if view == "FTU": return lab == "N"
    if role == "s": return lab == ("X" if f == P else "C")
    if view == "SHTG": return lab == "C"
    if f != P: return lab == "C"
    return lab in (("N", "C") if ptype == "revocation" else ("N",))
for M in ("muse-spark-1.3", "muse-ember-1.1"):
    for v in ("SHTG", "FTT", "FTU"):
        ex = Counter(); fld = Counter(); verd = {"s": Counter(), "a": Counter()}; errs = Counter()
        for p in sorted(Path(f"runs/OF{v}_{M}").glob("*.json")):
            role = p.stem[-1]; ptype = p.stem.split("_")[1]
            pl = (json.loads(p.read_text()).get("plan") or {}).get("verdicts") or [{}]
            d = pl[0] if isinstance(pl[0], dict) else {}; fields = d.get("fields") or {}
            verd[role][d.get("verdict", "UNPARSED")] += 1
            good = [ok(v, role, ptype, f, str(fields.get(f, "?"))) for f in FS]
            ex[role] += all(good); fld["ok"] += sum(good); fld["n"] += 4
            for f, g in zip(FS, good):
                if not g: errs[(role, "patched" if f == FIELD[ptype] else "other", str(fields.get(f, "?")))] += 1
        print(M, v, "verdicts stale", dict(verd["s"]), "amended", dict(verd["a"]), "| item exact stale", ex["s"], "amended", ex["a"],
              "| field acc", f"{fld['ok']}/{fld['n']}", "| errors", dict(errs))
