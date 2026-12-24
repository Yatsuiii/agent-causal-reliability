"""OC: the C9 core cells on open-weight models by forced choice (layer-streamed prefill on CPU, no API, $0).
Usage: python3 oc_run.py <hf_repo> <out.json> [n_items]
Items: the frozen second-model package (SHM1, SHTG, SHAN, SHVC; 24 each, prompts byte-identical to arm U) plus SHTH, built here from
SHAN by replacing the false typed 'none' with the true typed line of arm T (the hidden signed operation is listed)."""
import copy, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent; EAL = R / "2026-11-07-eal-repair-001"
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
import ig2_run as I
from layerstream import Runner, share_prefixes
from huggingface_hub import snapshot_download
ns = {"__file__": str(EAL / "run.py")}; src = (EAL / "run.py").read_text()
exec(compile(src[:src.index("def call(")], "run.py", "exec"), ns)  # the frozen prompt builder only; nothing that calls an API
CELLS = ("SHM1", "SHTG", "SHAN", "SHTH", "SHVC")
def items():
    out = []
    P = {c: json.loads((R / "2026-12-12-second-model-package-001" / f"mems_CORE_{c}.json").read_text()) for c in CELLS if c != "SHTH"}
    P["SHTH"] = []
    for m in P["SHAN"]:
        m = copy.deepcopy(m); n = m["patch_seq"]
        m["history"], k = re.subn(r": none\. None of the entries not shown is a signed operation\.", f": #{n:04d}. The other entries not shown are not signed operations.", m["history"])
        assert k == 1; P["SHTH"].append(m)
    for i in range(len(P["SHM1"])):
        for c in CELLS: out.append(dict(cell=c, mem_id=P[c][i]["mem_id"], ptype=P[c][i]["ptype"], prompt=ns["prompt"]("U", P[c][i]), aid=P[c][i]["payload"]["authorizations"][0]["authorization_id"]))
    return out
def main():
    repo, out = sys.argv[1], Path(sys.argv[2]); path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"])
    tk = I.Tok(path); its = items(); its = its[:int(sys.argv[3])] if len(sys.argv) > 3 else its
    ids = [tk.enc(x["prompt"], '{"verdicts": [{"authorization_id": "%s", "verdict": "' % x["aid"])[1] for x in its]
    sh = share_prefixes(ids); print(repo, len(ids), "items", sum(len(x["ids"]) for x in sh), "tokens", flush=True); t0 = time.time()
    res = Runner(path).run([dict(x, logit_pos=[-1]) for x in sh], reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([dict(cell=x["cell"], mem_id=x["mem_id"], ptype=x["ptype"], lab=r["logp"]) for x, r in zip(its, res)], indent=0)); print("done", round(time.time() - t0), "s")
if __name__ == "__main__": main()
