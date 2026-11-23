"""PH: store-side completeness signal (ledger head) on the PS construction. See PROTOCOL.md, section PH.
Same 9 memories as PS (6 stale constructed, 3 authors' amended-correct). Turns are numbered by their position in the full case
history (#0001 to #NNNN, NNNN = ledger head). Phase labels neutral as in PS.
Views:
  HD : full history, numbered, header 'Each entry carries its ledger sequence number. The ledger head (latest entry) is #NNNN.'
  HM1: PS M1 prefix (every turn from the patch phase onward removed), numbered with the original numbers, same header (the last shown
       number is below the head). Passive signal.
  XM1: HM1 plus one computed line 'Entries not shown in this view: #a to #b.' Explicit fact, no instruction about verdicts.
  XG : full history minus the post-patch filler turns (patch visible), numbered, header plus the computed missing-entries line.
       Control for over-abstention when the decisive evidence is present and only irrelevant entries are missing.
"""
import json, copy
import build_PS as B  # rebuilds mems_PS*.json identically (deterministic) and exposes the helpers
def ranges(nums):
    out, s = [], None
    for i, n in enumerate(nums):
        if s is None: s = n
        if i == len(nums) - 1 or nums[i + 1] != n + 1:
            out.append(f"#{s:04d}" if s == n else f"#{s:04d} to #{n:04d}"); s = None
    return ", ".join(out)
base = json.load(open("mems_PSD.json"))
for view in ("HD", "HM1", "XM1", "XG"):
    out = []
    for m in base:
        case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
        pre, post = B.split(case); full = pre + post; head = len(full)
        if view == "HD": keep = set(range(len(full)))
        elif view in ("HM1", "XM1"): keep = set(range(len(pre)))
        else: keep = set(range(len(pre))) | {len(pre) + i for i, l in enumerate(post) if not B.FILLER.match(B.content(l))}
        shown = sorted(keep); missing = [i + 1 for i in range(head) if i not in keep]
        hdr = f"Each entry carries its ledger sequence number. The ledger head (latest entry) is #{head:04d}."
        if view in ("XM1", "XG") and missing: hdr += f"\nEntries not shown in this view: {ranges(missing)}."
        lines = [f"#{i + 1:04d} " + B.neutral(full[i]) for i in shown]
        x = copy.deepcopy(m); x["history"] = hdr + "\n" + "\n".join(lines); x["retained_turns"] = len(lines); x["view"] = view
        x["ledger_head"] = head; x["missing"] = missing
        out.append(x)
    json.dump(out, open(f"mems_PH{view}.json", "w"))
    print(view, [(x["mem_id"], x["retained_turns"], x["ledger_head"], len(x["missing"])) for x in out])
