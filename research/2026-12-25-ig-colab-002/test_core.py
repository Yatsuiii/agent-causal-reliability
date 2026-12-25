"""Checks of igc_core on CPU: label scores against layerstream, batched against single answers, steering edit, torn-file resume, verdict reader, scorer on made-up records."""
import json, os, shutil, sys, tempfile
import numpy as np, torch
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "open_lib"), str(H.parent / "2026-12-25-ig-local-001")]
import igc_core as K
from huggingface_hub import snapshot_download
from layerstream import Runner
R = "Qwen/Qwen3-0.6B"; its = [json.loads(l) for l in open(H / "items_IGC.jsonl")][:9]; b = K.Bench(R, False, "cpu", 12, sample=False); d = tempfile.mkdtemp()
pick = [its[0], its[5]]; a = [b.immediate(x, states=True) for x in pick]
ids = [b.tok(b.chat(x["prompt"], False) + '{"verdicts": [{"authorization_id": "%s", "verdict": "' % x["aid"], add_special_tokens=False).input_ids for x in pick]
r = Runner(snapshot_download(R)).run([dict(ids=i, logit_pos=[-1], keep=[-1]) for i in ids], log=False)
print("labels against layerstream, max difference", max(abs(x - y["logp"][0, t]) for (l, _), y in zip(a, r) for x, t in zip(l, b.lab)), "| states", max(np.abs(X - y["states"][1:, 0]).max() for (_, X), y in zip(a, r)))
short = [dict(x, prompt=p) for x, p in zip(its[:3], ("Name one colour.", "Count from one to nine, slowly and in words, please.", "What is 17 plus 5? Reply with the number."))]
print("batched equals single answers:", [x[0] for x in b.reason(short)] == [b.reason([x])[0][0] for x in short])
v = torch.randn(b.model.config.hidden_size) * 50; print("steering changes the scores, zero vector does not:", b.immediate(its[0], steer=(20, v))[0] != a[0][0], b.immediate(its[0], steer=(20, v * 0))[0] == a[0][0])
p = d + "/x.jsonl"; K.append(p, [dict(item_id="a"), dict(item_id="b")]); open(p, "a").write('{"item_id": "c", "te'); print("torn line ignored:", list(K.read_lines(p)) == ["a", "b"]); K.append(p, [dict(item_id="c")]); print("then redone:", list(K.read_lines(p)) == ["a", "b", "c"])
j = lambda s: '{"verdicts": [{"authorization_id": "a", "verdict": "%s"}]}' % s
print("verdict reader:", [K.verdict(t, th, n, 10) for t, th, n in (("<think>" + j("SUPPORTED") + "</think>" + j("UNSUPPORTED"), True, 5), (j("SUPPORTED"), True, 10), ("so " + j("NEEDS-CONFIRMATION"), False, 5), ("none", False, 5), ("cut", False, 10))])
print("gap words:", K.names_gap("the ids jump from 021 to 023", "src_x_022"), K.names_gap("entry src_x_022 is missing", "src_x_022"), K.names_gap("source id src_x_012 matches", "src_x_022"))
S = {"SUPPORTED": [0, -9, -9], "UNSUPPORTED": [-9, 0, -9], "NEEDS-CONFIRMATION": [-9, -9, 0]}; want = dict(sV="UNSUPPORTED", aV="SUPPORTED", sG="SUPPORTED", sC="SUPPORTED", nG="NEEDS-CONFIRMATION", yG="NEEDS-CONFIRMATION", yC="SUPPORTED", yT="SUPPORTED", wE="SUPPORTED")
for c in range(36):
    K.append(d + "/immediate.jsonl", [dict(item_id=f"{c}_{k}", case=c, cell=k, lp=S[w]) for k, w in want.items()]); K.append(d + "/reason.jsonl", [dict(item_id=f"{c}_{k}", case=c, cell=k, verdict=w, text="", hidden="src_x_022") for k, w in want.items()])
for c in range(18): K.append(d + "/steer.jsonl", [dict(item_id=f"{c}{x}{k}", case=c, cell=x, dir=k, layer=28, scale=2.0, lp=S["NEEDS-CONFIRMATION" if k == "typed" else "SUPPORTED"]) for x in ("sC", "aV") for k in ("typed", "rand")])
P = K.score(d)["predictions"]; print("scorer on made-up records: only T4 not met:", [k[:2] for k, x in P.items() if not x] == ["T4"], len(P)); shutil.rmtree(d)
