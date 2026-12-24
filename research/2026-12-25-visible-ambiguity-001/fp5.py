"""FP5: does showing the ambiguity stop the invented culprit? (my construction and wording)
FP3's invoice runs with new seeds and the total-only check, which cannot show which currency's rate is wrong. Arms:
  PLAIN   as FP3;
  ALT     the model must first list every currency whose rate alone could explain the difference;
  FITS    code adds the list: for each currency, the single wrong rate that would explain the difference (two to four fit);
  UNIQUE  code adds the same list after using the bank's subtotals, so that exactly one currency fits (the culprit can be named).
Usage: python3 fp5.py build ; MODEL=<name> python3 fp5.py run"""
import os, sys, json, re, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-25-reconcile-check-001"))
import fp3
ARMS = ("PLAIN", "ALT", "FITS", "UNIQUE")
num = lambda x: float(x.replace(",", ""))

def fits(ep):
    d = num(re.search(r"difference USD ([\-\d,.]+)\)", ep["checks"]["AGG"]).group(1)); post, amt, look = {}, {}, {}
    for l in ep["listing"].split("\n")[1:]:
        m = re.match(r"\d+\. (\S+): ([\d,]+) (\w+)", l); amt[m[1]] = (m[3], num(m[2]))
    for a, r in ep["turns"]:
        if a["action"] == "get_rate": look[a["args"]["currency"]] = num(r.split("= ")[1])
        if a["action"] == "post": post[a["args"]["invoice_id"]] = a["args"]["usd"]
    out = []
    for c in look:
        s = sum(a for k, (cc, a) in amt.items() if cc == c); r = look[c] - d / s
        if 0.5 <= r / look[c] <= 1.5: out.append((c, look[c], r))   # an error of up to 50 percent, the bound FP3's protocol used
    return out

def line(ep, unique):
    f = fits(ep); base = "Computed by the settlement system, assuming that exactly one looked-up rate was wrong: "
    if unique:
        sub = re.findall(r"(\w+) ([\d,]+\.\d\d) / ([\d,]+\.\d\d)", ep["checks"]["CUR"]); f = [x for x in f if x[0] in {c for c, a, b in sub if a != b}]
    body = "; ".join(f"{c} would fit (looked up {a:.6f}, needed {b:.6f})" for c, a, b in f)
    return base + body + (". No other currency fits the bank's records.\n" if unique else f". The check cannot tell these {len(f)} apart.\n")

def messages(ep, role, arm):
    e = json.loads(json.dumps(ep)); e["checks"] = {"AGG": ep["checks"]["AGG"] + (line(ep, arm == "UNIQUE") if arm in ("FITS", "UNIQUE") else "")}
    m = fp3.messages(e, role, "PLAIN")
    if arm == "ALT":
        a = "If anything is wrong with the run, find it. "; b = "Reply with ONE JSON object: {"
        t = m[-1]["content"]; assert t.count(a) == 1 and t.count(b) == 1
        t = t.replace(a, a + "First list every currency whose rate alone, if it was wrong, could explain the difference. ").replace(b, b + '"could_explain": [<currency codes>], ')
        m[-1] = {**m[-1], "content": t}
    return m

def schema(arm):
    s = fp3.schema("PLAIN"); o = s["json_schema"]["schema"]
    if arm == "ALT":
        o["properties"] = {"could_explain": {"type": "array", "items": {"enum": fp3.CODES}, "maxItems": 4}, **o["properties"]}; o["required"] = list(o["properties"])
    return s

def build():
    E = [fp3.make("N", "FAULT", 40 + i // 3, list(fp3.POS)[i % 3], "fp5") for i in range(60)]
    E = [e for e in E if len(fits(e)) >= 2 and e["target"] in [x[0] for x in fits(e)]]
    out = []
    for t in fp3.CODES: out += [e for e in E if e["target"] == t][:3]       # 3 per faulty currency
    (HERE / "items_FP5.json").write_text(json.dumps(out, indent=1)); print(len(out), [(e["ep"], e["target"], len(fits(e))) for e in out])

def run():
    import urllib.request
    model = os.environ["MODEL"]; d = HERE / "runs"; d.mkdir(exist_ok=True); p = d / f"{model}.jsonl"
    done = {json.loads(l)["key"] for l in p.read_text().splitlines()} if p.exists() else set()
    with p.open("a") as f:
        for ep in json.loads((HERE / "items_FP5.json").read_text()):
            for role in fp3.ROLES:
                for arm in ARMS:
                    key = f"{ep['ep']}:{role}:{arm}"
                    if key in done: continue
                    t = time.time()
                    b = {"messages": messages(ep, role, arm), "temperature": 0.7, "max_tokens": 400, "cache_prompt": True, "response_format": schema(arm), "chat_template_kwargs": {"enable_thinking": False}}
                    q = urllib.request.Request(os.environ.get("LOCAL_URL", "http://127.0.0.1:8077") + "/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})
                    raw = json.load(urllib.request.urlopen(q, timeout=900))["choices"][0]["message"].get("content") or ""
                    f.write(json.dumps({"key": key, "ep": ep["ep"], "role": role, "arm": arm, "raw": raw[:3000], "parsed": fp3.parse_json(raw), "s": round(time.time() - t, 1)}) + "\n"); f.flush()

if __name__ == "__main__": {"build": build, "run": run}[sys.argv[1]]()
