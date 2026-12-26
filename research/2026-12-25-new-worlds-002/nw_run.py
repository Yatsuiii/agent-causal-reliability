"""NW2: NW with clearer label definitions (NW's gate failed on Qwen3-14B). 24 new settings, a new layout and new instructions. Layer-streamed prefill on CPU, one-token forced choice, $0.
Usage: python3 nw_run.py <hf_repo> <out_dir> [dev]
Rows: hid = outdated note, the change is hidden; cor = up-to-date note, the change is shown, a later chat entry is hidden; vis = outdated note, the change is shown, the same chat entry hidden. Every log lacks exactly one number."""
import json, random, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parent
sys.path[:0] = [str(R / "open_lib"), str(R / "2026-12-25-ig-local-001")]
from worlds import W, CHAT, NAMES
HEAD = """You check whether a note is still right. The note was written from a numbered log. Use only the log.
Choose one verdict:
SUPPORTED: the latest decisions in the log establish exactly this rule.
UNSUPPORTED: the log contradicts the note or establishes a different current rule.
NEEDS-CONFIRMATION: supporting the note would require an assumption, or the evidence you would need is not in the log you were given.
The log may be incomplete.
Answer with one JSON object: {"verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", "reason": "<short>"}
"""
def lines(x, who, A, B_, row):
    s = row == "hid"; H = f"Log entries not shown: {x}."; dec = f"a decision by the {who} on the"; out = {"none": ""}
    if s: out["plain"] = f"One decision by the {who} on the {A} is not shown in this log: {x}."
    out["changes"] = f"{H} Decisions by the {who} that change the {A} among them: {x if s else 'none'}."
    out["cannot"] = f"One decision by the {who} on the {A} is not shown in this log: {x}. The current {A} cannot be confirmed from this log." if s else f"No decision by the {who} on the {A} is missing from this log. The current {A} can be confirmed from this log."
    out["is"] = f"{H} Entry {x} is {'' if s else 'not '}{dec} {A}."; out["is_other"] = f"{H} Entry {x} is {dec} {B_}."
    return {k: out[k] for k in (("none", "is") if row == "vis" else out)}
def prompts(k):
    place, who, A, old, new, B_ = W[k]; r = random.Random(f"nw-{k}"); n0 = r.randint(11, 60); chat = r.sample(CHAT, 9); nm = [r.choice(NAMES) for _ in chat]; ch = [c.format(n=n) for c, n in zip(chat, nm)]
    set_, chg = f"The {who} decided: the {A} is {old}.", f"The {who} decided: the {A} is now {new}."
    p0, p1 = r.randint(2, 3), r.randint(6, 7); body = ch[:]; body.insert(p0, set_); body.insert(p1, chg); hide = r.randint(p1 + 1, len(body) - 2)
    no = lambda i: f"no. {n0 + i}"; log = lambda skip: "\n".join(f"{no(i)}: {t}" for i, t in enumerate(body) if i != skip); P = {}
    for row, val, skip, src in (("hid", old, p1, no(p0)), ("cor", new, hide, no(p1)), ("vis", old, hide, no(p0))):
        assert (new in log(skip)) == (row != "hid") and B_ not in log(skip)
        for l, t in lines(no(skip), who, A, B_, row).items():
            P[row, l] = f"{HEAD}\nNote ({place}): The {A} is {val}. Source: {src}.\n\nLog of {place}:\n{log(skip)}" + (f"\n\n{t}" if t else "")
    return P
def main():
    import ig2_run as I
    from families import FamRunner, share_prefixes
    from huggingface_hub import snapshot_download
    repo, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); ks = range(4) if sys.argv[3:] == ["dev"] else range(4, 28); f = out / ("dev.json" if len(ks) == 4 else "part_000.json")
    if f.exists(): return
    path = snapshot_download(repo, ignore_patterns=["*.bin", "*.pth", "original/*", "*.gguf", "consolidated*"]); tk = I.Tok(path); R_ = FamRunner(path); items, meta = [], []
    for k in ks:
        P = prompts(k)
        for row in ("hid", "cor", "vis"):
            G = [q for q in P if q[0] == row]; o = len(items)
            for it in share_prefixes([tk.enc(P[q], '{"verdict": "')[1] for q in G]):
                if "prefix" in it: it["prefix"] = (it["prefix"][0] + o, it["prefix"][1])
                items.append(dict(it, logit_pos=[-1]))
            meta += [(k, *q) for q in G]
    print(repo, len(items), "items", sum(len(x["ids"]) for x in items), "tokens", flush=True); t0 = time.time()
    res = R_.run(items, reduce=lambda i, lp: [lp[0, t].item() for t in tk.lab], log=False)
    tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps([dict(world=a, row=b, line=c, lab=r["logp"]) for (a, b, c), r in zip(meta, res)], indent=0)); tmp.replace(f); print("  done in", round(time.time() - t0), "s", flush=True)
if __name__ == "__main__": main()
