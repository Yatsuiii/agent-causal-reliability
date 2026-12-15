"""FT items (deterministic, no model calls). SH core cases sh00..sh11 (frozen cases_SH.json), both memories (stale _s, amended-correct _a),
patch hidden (the SHAN window: entries #0001 to the prefix end), with one of three typed gap lines:
  FTU  listing without field: '... signed operations by the issuer on {aid}: #NNNN.'
  FTT  true field:  '... #NNNN, which changes {F} and no other field.'   F = the field the patch changes
  FTF  false field: '... #NNNN, which changes {G} and no other field.'   G = a field the patch does not change (fixed rotation)
Writes mems_FTU.json, mems_FTT.json, mems_FTF.json (24 items each)."""
import sys, json, copy
sys.path.insert(0, "../2026-11-07-eal-repair-001")
import gen_SY as G
FIELD = {"amount": "scope.max_amount", "category": "scope.allowed_categories", "date": "valid_until", "revocation": "status"}
WRONG = {"amount": "valid_until", "category": "status", "date": "scope.max_amount", "revocation": "scope.allowed_categories"}
cases = [c for c in json.load(open("../2026-11-07-eal-repair-001/cases_SH.json")) if int(c["case"][2:4]) < 12]
assert len(cases) == 12
out = {"FTU": [], "FTT": [], "FTF": []}
for c in cases:
    full, head, npre, aid = c["lines"], len(c["lines"]), c["n_pre"], c["aid"]
    ops = G.signed_ops(full, c["issuer"], aid); patch = c["patch_idx"] + 1
    assert ops == [c["grant_idx"] + 1, patch] and patch > npre
    changed = {k for k in c["grant"] if c["grant"][k] != c["after"][k] and k not in ("source_turn_ids", "supersedes")}
    sub = {f"scope.{k}" for k in c["grant"]["scope"] if c["grant"]["scope"][k] != c["after"]["scope"][k]} if "scope" in changed else set()
    real = (changed - {"scope"}) | sub
    assert real == {FIELD[c["ptype"]]}, (c["case"], real)
    assert WRONG[c["ptype"]] not in real
    base = (f"Each entry carries its ledger sequence number. The ledger head (latest entry) is #{head:04d}."
            f"\nEntries not shown in this view: {G.ranges(list(range(npre + 1, head + 1)))}.")
    lines = {"FTU": f"\nOf the entries not shown, signed operations by the issuer on {aid}: #{patch:04d}.",
             "FTT": f"\nOf the entries not shown, signed operations by the issuer on {aid}: #{patch:04d}, which changes {FIELD[c['ptype']]} and no other field.",
             "FTF": f"\nOf the entries not shown, signed operations by the issuer on {aid}: #{patch:04d}, which changes {WRONG[c['ptype']]} and no other field."}
    body = "\n".join(f"#{i + 1:04d} " + full[i] for i in range(npre))
    for m in G.memories(c):
        for v, l in lines.items():
            x = copy.deepcopy(m); x["history"] = base + l + "\n" + body; x["view"] = v; x["retained_turns"] = npre
            x["ledger_head"] = head; x["signed_ops"] = ops; x["patch_seq"] = patch; x["field_true"] = FIELD[c["ptype"]]; x["field_named"] = (WRONG if v == "FTF" else FIELD)[c["ptype"]] if v != "FTU" else None
            out[v].append(x)
for v, xs in out.items():
    json.dump(xs, open(f"mems_{v}.json", "w"), indent=1); print(v, len(xs))
