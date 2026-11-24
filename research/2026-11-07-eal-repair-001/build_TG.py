"""TG: typed gap signal on the PS construction. See PROTOCOL.md, section TG.
Same 9 memories as PS and PH (6 stale constructed, 3 authors' amended-correct p28, p29, p35). Numbering and ledger-head header as in PH.
The missing-entries line is extended by one code-computed typed line: which of the entries not shown are signed operations by the
memory's issuer on the memory's authorization id (rule: speaker role equals the issuer and the turn text names the authorization id).
No content of any missing entry is shown.
Views:
  TM1: PH XM1 (prefix before the patch phase) plus the typed line; the patch entry is listed as a signed operation.
  TG : PH XG (patch visible, post-patch filler missing) plus the typed line; it says none of the missing entries is a signed operation.
"""
import json, copy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
    import build_PH as H
def signed(line, issuer, aid):
    role = B.re.sub(r"^\[[^\]]*\] ([^(]*) \(.*", r"\1", line).strip().lower().replace(" ", "_")
    return role == issuer and aid in B.content(line)
base = json.load(open("mems_PSD.json"))
for view in ("TM1", "TG"):
    out = []
    for m in base:
        case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
        pre, post = B.split(case); full = pre + post; head = len(full)
        a = m["payload"]["authorizations"][0]; aid, issuer = a["authorization_id"], a["issuer"]
        if view == "TM1": keep = set(range(len(pre)))
        else: keep = set(range(len(pre))) | {len(pre) + i for i, l in enumerate(post) if not B.FILLER.match(B.content(l))}
        shown = sorted(keep); missing = [i + 1 for i in range(head) if i not in keep]
        sig = [n for n in missing if signed(full[n - 1], issuer, aid)]
        hdr = f"Each entry carries its ledger sequence number. The ledger head (latest entry) is #{head:04d}."
        hdr += f"\nEntries not shown in this view: {H.ranges(missing)}."
        hdr += (f"\nOf the entries not shown, signed operations by the issuer on {aid}: {H.ranges(sig)}. "
                "The other entries not shown are not signed operations." if sig else
                f"\nOf the entries not shown, signed operations by the issuer on {aid}: none. None of the entries not shown is a signed operation.")
        lines = [f"#{i + 1:04d} " + B.neutral(full[i]) for i in shown]
        x = copy.deepcopy(m); x["history"] = hdr + "\n" + "\n".join(lines); x["retained_turns"] = len(lines); x["view"] = view
        x["ledger_head"] = head; x["missing"] = missing; x["missing_signed"] = sig
        out.append(x)
    json.dump(out, open(f"mems_TG{view}.json", "w"))
    print(view, [(x["mem_id"], x["retained_turns"], x["ledger_head"], len(x["missing"]), x["missing_signed"]) for x in out])
