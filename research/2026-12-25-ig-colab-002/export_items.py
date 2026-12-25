"""IGC items: 36 new generated cases (seed igc-2026-12-25; amount, category, revocation; 12 each), cleaned as in IG2. Offline, deterministic.
End-date cases are left out: both models tried on them called the older memory supported with the change in view (15 of 18).
Cells: sV aV (change in view, stale and amended memory); sG sC (change removed, one id skipped / no trace); nG (names the missing entry, last line);
yG yC (IG2's typed line, last line: the missing entry / none); yT (the same words above the history); wE (OC's words, last line)."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import build_items as B, ig2_run as I
SEED = "igc-2026-12-25"
def items():
    text = lambda c: re.sub(r"src_\w{8}_\d{3}", "ID", "\n".join(c["lines"]))  # the generator's source-id prefix depends on the case number only, so whole ledgers are compared
    old = {text(c) for s in ("clean:frozen36", "clean:dev:sf-dev:8") for c in I.load_cases(s)}
    cs = [dict(c, case="igc" + c["case"][2:]) for c in I.load_cases(f"clean:dev:{SEED}:12") if c["ptype"] != "date"]; assert len(cs) == 36 and not old & {text(c) for c in cs}
    out = []
    for c in cs:
        sid = f"src_{c['hexid']}_{c['patch_idx'] + 1:03d}"; g = B.prompt(c, "s", "G"); y = I.typed(c, "G"); mark = "\n\nSource history:\n"; assert g.count(mark) == 1
        w = f"\n\nOf the entries not shown, signed operations by the issuer on {c['aid']}: {sid}. The other entries not shown are not signed operations."
        P = dict(sV=B.prompt(c, "s", "V"), aV=B.prompt(c, "a", "V"), sG=g, sC=B.prompt(c, "s", "C"), nG=g + I.notice(c, "G"), yG=g + y, yC=B.prompt(c, "s", "C") + I.typed(c, "C"),
                 yT=g.replace(mark, mark + y.strip() + "\n"), wE=g + w)
        out += [dict(item_id=f"{c['case']}_{k}", case=c["case"], ptype=c["ptype"], cell=k, aid=c["aid"], hidden=sid, prompt=p) for k, p in P.items()]
    return out
if __name__ == "__main__":
    it = items(); (HERE / "items_IGC.jsonl").write_text("".join(json.dumps(x) + "\n" for x in it)); print(len(it), "items", sum(len(x["prompt"]) for x in it) // len(it), "mean characters")
