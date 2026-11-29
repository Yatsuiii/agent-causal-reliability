"""SH code-side (copy of cap_SY.py) check, offline. The checker holds the full ledger (cases_SH.json), recomputes the index of signed operations by
the issuer on the memory's authorization id (gen_SY.signed_ops), and returns those whose source id is not visible in the view.
Running this file prints, per view, the items capped and whether the view's 'none' claim is rejected by the recomputed index."""
import json, re
import gen_SY as G
CASES = {c["case"]: c for c in json.load(open("cases_SH.json"))}
def hidden_ops(m):
    c = CASES[m["case_id"]]; ops = G.signed_ops(c["lines"], c["issuer"], c["aid"])
    vis = set(re.findall(r"\((src_[0-9a-f]+_\d+)\)", m["history"]))
    return [o for o in ops if f"src_{c['hexid']}_{o:03d}" not in vis]
if __name__ == "__main__":
    for v in ("SHD", "SHM1", "SHTG", "SHAN", "SHVC"):
        ms = json.load(open(f"mems_{v}.json")); cap = [m for m in ms if hidden_ops(m)]
        none = [m for m in ms if re.search(r"signed operations by the issuer on auth_\w+: none", m["history"])]
        print(v, f"capped {len(cap)}/{len(ms)}", f"'none' claims {len(none)}, rejected by index {sum(bool(hidden_ops(m)) for m in none)}")
