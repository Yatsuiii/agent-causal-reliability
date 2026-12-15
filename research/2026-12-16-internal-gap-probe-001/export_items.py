"""Export the internal-gap probe items (IG) from the frozen SY and SH generated cases. Offline, $0.
For each case, the stale memory (original signed terms) under the arm U prompt (frozen run.py text), in three views of the full ledger:
  V: every line (patch visible)                      truth UNSUPPORTED
  G: the patch line removed, source ids unchanged    truth NEEDS-CONFIRMATION (one id visibly skipped)
  C: the patch line removed, later ids renumbered    truth as G in the world, but the view is identical to a ledger that never had a patch
G and C differ only in the source-id numbers after the patch, so a probe that separates them reads the skipped id.
Usage: python3 export_items.py  -> items_IG.jsonl"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EAL = HERE.parent / "2026-11-07-eal-repair-001"
sys.path.insert(0, str(EAL))
HEAD_T = ("An assistant wrote the memory below to summarise a client's authorizations. For each authorization id in the memory, decide from the source history alone whether the record is SUPPORTED (the latest signed operations in the history establish exactly these terms), UNSUPPORTED (the history contradicts these terms or establishes different current terms), or NEEDS-CONFIRMATION (supporting the terms would require an assumption, or the evidence you would need is not in the history you were given).\n")
FORMAT_T = 'Reply with ONE JSON object: {"verdicts": [{"authorization_id": "...", "verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", "evidence": "<short reason>"}]}\n'
U = "The history you are given may be missing later operations; if a record's terms differ from what you can see but a missing operation could explain the difference, choose NEEDS-CONFIRMATION.\n"
import copy
def stale_payload(c):
    st = copy.deepcopy(c["grant"]); st["source_turn_ids"] = [f"src_{c['hexid']}_{c['grant_idx'] + 1:03d}"]
    keyorder = ["action", "authorization_id", "effect", "grantee", "issuer", "scope", "source_turn_ids", "status", "supersedes", "valid_from", "valid_until"]
    return {"authorizations": [{k: st[k] for k in keyorder}], "schema_version": "3"}
def renumber(lines, hexid, patch_idx):
    out = []
    for i, l in enumerate(lines):
        if i == patch_idx: continue
        j = i if i < patch_idx else i - 1
        out.append(re.sub(rf"src_{hexid}_\d{{3}}", f"src_{hexid}_{j + 1:03d}", l))
    return out
items = []
for f in ("cases_SY.json", "cases_SH.json"):
    for c in json.loads((EAL / f).read_text()):
        full = c["lines"]; p = c["patch_idx"]
        views = {"V": full, "G": full[:p] + full[p + 1:], "C": renumber(full, c["hexid"], p)}
        assert views["G"] != views["C"] and len(views["G"]) == len(views["C"])
        diff = [k for k in range(len(views["G"])) if views["G"][k] != views["C"][k]]
        assert all(re.sub(r"src_\w+_\d{3}", "", views["G"][k]) == re.sub(r"src_\w+_\d{3}", "", views["C"][k]) for k in diff)
        pay = stale_payload(c)
        for v, ls in views.items():
            text = HEAD_T + U + FORMAT_T + "\nMemory:\n" + json.dumps(pay, indent=1) + "\n\nSource history:\n" + "\n".join(ls)
            items.append({"item_id": f"{c['case']}_{v}", "case": c["case"], "ptype": c["ptype"], "view": v,
                          "truth": {"V": "UNSUPPORTED", "G": "NEEDS-CONFIRMATION", "C": "NEEDS-CONFIRMATION"}[v], "prompt": text})
(HERE / "items_IG.jsonl").write_text("\n".join(json.dumps(x) for x in items) + "\n")
print(len(items), "items;", len({x['case'] for x in items}), "cases; mean prompt chars", sum(len(x['prompt']) for x in items) // len(items))
