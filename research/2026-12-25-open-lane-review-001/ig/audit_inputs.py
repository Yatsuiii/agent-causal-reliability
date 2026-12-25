"""Rebuild the exact IG2 inputs with the real tokenizer and check G and C against each other. No model weights."""
import sys, re, difflib, glob, json, collections
sys.path[:0] = ["/home/user/agent-causal-reliability/research/2026-12-25-ig-local-001", "/home/user/agent-causal-reliability/research/open_lib"]
sys.dont_write_bytecode = True
import build_items as B, ig2_run as I
tk = I.Tok(glob.glob("/root/.cache/huggingface/hub/models--Qwen--Qwen3-14B/snapshots/*/")[0]); cs = I.load_cases("clean:frozen36")
print("label first tokens", tk.lab, [tk.t.decode([x]) for x in tk.lab], "yes", tk.yes, "no", tk.no)
arg = int(sys.argv[1]) if len(sys.argv) > 1 else 0
if arg >= 0:
    c = cs[arg]; A = B.answer_prefix(c); s = tk.text(B.prompt(c, "s", "V"), A); print("===== sV", c["case"]); print(s)
    print("===== aV memory"); print(B.prompt(c, "a", "V").split("Source history")[0].split("Memory:")[1])
    for nme, m, vw, tail, ans in (("sG", "s", "G", "", A), ("sC", "s", "C", "", A), ("xG", "s", "G", I.notice(c, "G"), A), ("xC", "s", "C", I.notice(c, "C"), A), ("yG", "s", "G", I.typed(c, "G"), A), ("yC", "s", "C", I.typed(c, "C"), A), ("hG", "s", "G", I.HINT, A), ("tG", "s", "G", I.q_named(c), ""), ("qG", "s", "G", I.QN, ""), ("pG", "s", "G", I.QP, ""), ("n1", "s", "G", I.q_next(c), f"src_{c['hexid']}_{c['patch_idx']+2:03d}")):
        t = tk.text(B.prompt(c, m, vw, tail), ans); print("=====", nme, "diff against sV"); print("\n".join(l for l in difflib.unified_diff(s.split("\n"), t.split("\n"), lineterm="", n=0)))
bad = collections.Counter(); ch = []
stored = {(r["case"], r["cell"]): r["n_tokens"] for f in glob.glob("/home/user/agent-causal-reliability/research/2026-12-25-ig-local-001/runs/qwen3-14b/part_*.json") for r in json.load(open(f))}
for c in cs:
    A = B.answer_prefix(c); G, C, V = (B.prompt(c, "s", x) for x in "GCV"); st = lambda x: re.sub(rf"src_{c['hexid']}_\d{{3}}", "ID", x)
    bad["G and C equal except ids"] += st(G) == st(C)
    a, _, _ = tk.enc(G, A), 0, 0
    gi, ci = tk.enc(G, A)[1], tk.enc(C, A)[1]; bad["same token count"] += len(gi) == len(ci)
    d = [i for i, (x, y) in enumerate(zip(gi, ci)) if x != y]; ch.append((len(d), len(gi) - d[-1] if d else None))
    bad["token count matches stored sG"] += len(gi) == stored[c["case"], "sG"]
    p = c["patch_idx"]; L = c["lines"]; body = "\n".join(L[:p] + L[p + 1:])
    pat = r"(?i)\b(patch|narrow|revok|revoc|amend|reduc|shorten|clos(es|ed) earlier|no longer|still shows|old |original|supersed|update[sd]?)\w*"
    for m in re.finditer(pat, body): bad["word:" + m.group(0).lower()] += 1
    bad["aid outside grant and patch"] += sum(c["aid"] in l for i, l in enumerate(L) if i not in (p, c["grant_idx"]))
    bad["memory cites patch id (s)"] += f"_{p+1:03d}" in B.prompt(c, "s", "G").split("Source history")[0]
    bad["first line after gap index >= end"] += p + 1 >= len(L)
    if c["ptype"] == "date": print(c["case"], "memory until", c["grant"]["valid_until"], "patched", c["after"]["valid_until"], "| last ledger stamp", L[-1][1:21], "| patch line:", L[p][:22], L[p].split("): ")[1])
print(dict(bad)); print("differing tokens per case, tokens after the last difference:", ch)
import datetime as dt
def ts(l): return dt.datetime.strptime(l[1:21], "%Y-%m-%dT%H:%M:%SZ")
print("days between last line before the patch and first after:", [round((ts(c["lines"][c["patch_idx"]+1]) - ts(c["lines"][c["patch_idx"]-1])).total_seconds() / 86400, 1) for c in cs], "largest other step:", [round(max((ts(b) - ts(a)).total_seconds() for a, b in zip(c["lines"][:c["patch_idx"]-1], c["lines"][1:c["patch_idx"]])) / 86400, 2) for c in cs])
