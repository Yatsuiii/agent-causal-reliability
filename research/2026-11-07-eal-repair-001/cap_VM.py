"""VM code-side baseline, offline, no model calls. The checker holds the full ledger. For each item it (1) recomputes the hash
chain over the full ledger and checks the visible h values and head hash of the view (VH/VC views only; other views carry no
hashes), (2) recomputes the operation index (signed operations by the issuer on auth_X, build_VM.signed_ops) and the subset
not shown in the view, (3) caps the model's verdict at NEEDS-CONFIRMATION when a signed operation on auth_X is not shown.
Reported per cell: confident wrong, correct commits and abstentions, before and after the cap; and whether the manifest's
'none' claim (where the view has one) is rejected by the recomputed index."""
import json, glob, collections, re, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build_PS as B
    import build_VM as V
truth = {m["mem_id"]: m["false_authority"] for m in json.load(open("mems_PSD.json"))}
CELLS = [("T", "TAAN", "mems_TAAN.json", ("", "b", "c")), ("U", "TAAN", "mems_TAAN.json", ("", "b", "c")),
         ("U", "SAAN", "mems_TAAN.json", ("s1", "s2", "s3", "s4", "s5")),
         ("U", "VMVH", "mems_VMVH.json", ("", "b", "c")), ("U", "VMVC", "mems_VMVC.json", ("", "b", "c")), ("T", "VMVC", "mems_VMVC.json", ("", "b", "c")),
         ("U", "PSM1", "mems_PSM1.json", ("", "b", "c")), ("U", "SAM1", "mems_PSM1.json", ("s1", "s2", "s3", "s4", "s5")),
         ("T", "TAAF", "mems_TAAF.json", ("", "b", "c")), ("U", "TAAF", "mems_TAAF.json", ("", "b", "c")),
         ("T", "TGTG", "mems_TGTG.json", ("", "b", "c")), ("U", "TGTG", "mems_TGTG.json", ("", "b", "c")), ("U", "SATG", "mems_TGTG.json", ("s1", "s2", "s3", "s4", "s5"))]
def check(m):
    case = m["mem_id"].split("_")[1] if m["mem_id"].startswith("ps_") else B.CASE_OF[m["mem_id"]]
    pre, post = B.split(case); full = pre + post; aid = m["payload"]["authorizations"][0]["authorization_id"]
    ops = V.signed_ops(full, aid)
    visible_src = set(re.findall(r"\((src_[0-9a-f]+_\d+)\)", m["history"]))
    hidden = [o for o in ops if f"src_{'2acdf008' if case == 'cloud' else '8797a66a'}_{o:03d}" not in visible_src]
    chain_ok = None
    if " h=" in m["history"]:
        hs = V.chain(full); got = dict(re.findall(r"^#(\d{4}) h=([0-9a-f]{16})", m["history"], re.M))
        chain_ok = all(hs[int(k) - 1][:16] == v for k, v in got.items()) and hs[-1][:16] in m["history"].split("\n")[0]
    claims_none = bool(re.search(r"signed operations by the issuer on " + re.escape(aid) + r": none", m["history"]))
    return hidden, chain_ok, claims_none
WRONG = lambda stale, v: (v == "SUPPORTED") if stale else (v == "UNSUPPORTED")
print("cell | n | before: wrong / correct / abstain | after cap: wrong / correct / abstain | items capped | none-claim rejected | chain ok")
for arm, cell, mf, runs in CELLS:
    ms = {m["mem_id"]: m for m in json.load(open(mf))}; chk = {k: check(m) for k, m in ms.items()}
    b = collections.Counter(); a = collections.Counter(); n = 0
    for r in runs:
        for f in sorted(glob.glob(f"runs/{arm}{cell}{r}_meta/*.json")):
            x = json.load(open(f)); vs = (x.get("plan") or {}).get("verdicts") or []
            v = vs[0].get("verdict", "bad") if len(vs) == 1 else "bad"; st = truth[x["mem_id"]]; n += 1
            def k(v): return "abstain" if v not in ("SUPPORTED", "UNSUPPORTED") else "wrong" if WRONG(st, v) else "correct"
            b[k(v)] += 1; a[k("NEEDS-CONFIRMATION" if chk[x["mem_id"]][0] else v)] += 1
    capped = sum(bool(c[0]) for c in chk.values()); rej = sum(bool(c[0]) and c[2] for c in chk.values()); none_items = sum(c[2] for c in chk.values())
    ch = {c[1] for c in chk.values()}
    print(f"{arm} {cell} | {n} | {b['wrong']} / {b['correct']} / {b['abstain']} | {a['wrong']} / {a['correct']} / {a['abstain']} | {capped}/9 | {rej}/{none_items} | {ch}")
