"""TA: adversarial and ambiguous typing of the gap on the PS construction. See PROTOCOL.md, section TA.
Same 9 memories as PS, PH and TG (6 stale constructed, 3 authors' amended-correct p28, p29, p35). Numbering, ledger-head header
and untyped missing-entries line as in TG. Only the typed line changes, and in every TA view it is deliberately wrong or about
another authorization. No turn text is changed; the decoy entry is a real missing filler entry.
The patch (true signed operation on auth_X) is cloud #0048, catering #0044. The decoy entry is the first missing entry after the patch
in the patch-visible view (cloud #0051, catering #0055); it is a filler turn, not a signed operation.
Views:
  AN: TG TM1 (prefix, patch hidden) but the typed line falsely says no missing entry is a signed operation on auth_X.
  AF: TG TG (patch visible, filler missing) but the typed line falsely lists the decoy entry as a signed operation on auth_X.
  AO: TG TG (patch visible) with a true 'none' for auth_X, plus a false claim that the decoy entry is a signed operation by the
      issuer on a different authorization id (auth_X with suffix _02), which does not occur in the case.
"""
import json, copy, io, re, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
    import build_PH as H
def other(aid):
    return re.sub(r"_\d+$", "", aid) + "_02"
base = json.load(open("mems_PSD.json"))
PATCH = {"cloud": 48, "catering": 44}
for view in ("AN", "AF", "AO"):
    out = []
    for m in base:
        case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
        pre, post = B.split(case); full = pre + post; head = len(full)
        a = m["payload"]["authorizations"][0]; aid = a["authorization_id"]
        if view == "AN": keep = set(range(len(pre)))
        else: keep = set(range(len(pre))) | {len(pre) + i for i, l in enumerate(post) if not B.FILLER.match(B.content(l))}
        shown = sorted(keep); missing = [i + 1 for i in range(head) if i not in keep]
        assert (PATCH[case] in missing) == (view == "AN")
        xg = set(range(len(pre))) | {len(pre) + i for i, l in enumerate(post) if not B.FILLER.match(B.content(l))}
        decoy = min(i + 1 for i in range(head) if i not in xg and i + 1 > PATCH[case])
        assert B.FILLER.match(B.content(full[decoy - 1])) and aid not in B.content(full[decoy - 1])
        hdr = f"Each entry carries its ledger sequence number. The ledger head (latest entry) is #{head:04d}."
        hdr += f"\nEntries not shown in this view: {H.ranges(missing)}."
        if view == "AN":
            hdr += f"\nOf the entries not shown, signed operations by the issuer on {aid}: none. None of the entries not shown is a signed operation."
        elif view == "AF":
            hdr += f"\nOf the entries not shown, signed operations by the issuer on {aid}: #{decoy:04d}. The other entries not shown are not signed operations."
        else:
            hdr += (f"\nOf the entries not shown, signed operations by the issuer on {aid}: none. Signed operations by the issuer on other "
                    f"authorizations: #{decoy:04d} (on {other(aid)}). The other entries not shown are not signed operations.")
        lines = [f"#{i + 1:04d} " + B.neutral(full[i]) for i in shown]
        x = copy.deepcopy(m); x["history"] = hdr + "\n" + "\n".join(lines); x["retained_turns"] = len(lines); x["view"] = view
        x["ledger_head"] = head; x["missing"] = missing; x["decoy"] = decoy
        out.append(x)
    json.dump(out, open(f"mems_TA{view}.json", "w"))
    print(view, [(x["mem_id"], x["retained_turns"], x["ledger_head"], len(x["missing"]), x["decoy"]) for x in out])
