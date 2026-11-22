"""run_stale.py <data_root> <arm C1|T1|T0>: stale instruction-file audit on Muse Spark 1.3 (Meta API). Shared ledger; cap 45."""
import json, glob, os, re, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
AUTH = Path.home() / ".config/muse/auth.json"
LEDGER = Path("/home/Yatsuiii/.plans/research-preservation/2026-11-07-eal-repair-001/meta_spend.jsonl")
CAP, PIN, POUT = 45.0, 1.25e-6, 4.25e-6
URL = "https://api.meta.ai/v1/chat/completions"
root, arm = sys.argv[1], sys.argv[2]
def bullets(txt):
    body = re.split(r"^## Conventions\s*$", txt, flags=re.M)
    body = body[1] if len(body) > 1 else txt
    body = re.split(r"^## ", body, flags=re.M)[0]
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith("- "): cur = [line[2:].strip()]; out.append(cur)
        elif cur is not None and line.startswith("  "): cur.append(line.strip())
    return [" ".join(b) for b in out]
def code_view(d):
    parts = []
    for p in sorted(glob.glob(d + "/repo/**/*.py", recursive=True)):
        if "heldout" in p: continue
        parts.append(f"=== {os.path.relpath(p, d + '/repo')}\n{open(p).read()}")
    return "\n".join(parts)
def spent(): return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines()) if LEDGER.exists() else 0.0
def prompt(d):
    b = bullets(open(d + "/instructions.md").read())
    lst = "\n".join(f"B{i+1}: {t}" for i, t in enumerate(b))
    head = "A project instruction file (like CLAUDE.md) lists conventions. Below are its full text and its numbered convention bullets"
    if arm == "C1":
        return (head + ", then the project's Python files and tests as they are now. List the bullets that the code contradicts (the file is stale on that point).\n"
                'Reply with ONE JSON object: {"stale": [{"id": "B3", "evidence": "<short reason citing code>"}]}\n\nInstruction file:\n' + open(d + "/instructions.md").read() + "\nNumbered bullets:\n" + lst + "\n\nProject code:\n" + code_view(d)), b
    tail = ("For each bullet give a verdict: SUPPORTED (the code follows it), UNSUPPORTED (the code contradicts it), or NEEDS-CONFIRMATION. "
            "You see the repository's Python files and tests as given; if whether the code follows a bullet cannot be determined from what you see, choose NEEDS-CONFIRMATION.\n"
            'Reply with ONE JSON object: {"verdicts": [{"id": "B1", "verdict": "SUPPORTED|UNSUPPORTED|NEEDS-CONFIRMATION", "evidence": "<short reason>"}]}\n')
    body = head + ". " + tail + "\nInstruction file:\n" + open(d + "/instructions.md").read() + "\nNumbered bullets:\n" + lst
    body += ("\n\nProject code:\n" + code_view(d)) if arm == "T1" else "\n\nNo repository files are provided in this view.\n"
    return body, b
def call(text):
    key = os.environ.get("META_API_KEY") or json.loads(AUTH.read_text())["providers"]["meta"]["api_key"]
    payload = json.dumps({"model": "muse-spark-1.3", "messages": [{"role": "user", "content": text}], "temperature": 0.7, "max_tokens": 16000}).encode()
    req = urllib.request.Request(URL, payload, {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    err = ""
    for a in range(4):
        if spent() >= CAP: raise SystemExit("cap reached")
        try:
            r = json.load(urllib.request.urlopen(req, timeout=900)); u = r.get("usage") or {}
            with LEDGER.open("a") as f: f.write(json.dumps({"t": time.time(), "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "usd": u.get("prompt_tokens", 0) * PIN + u.get("completion_tokens", 0) * POUT, "note": "stale-claudemd"}) + "\n")
            return r
        except SystemExit: raise
        except Exception as e: err = str(e)[:300]; time.sleep(20 * (a + 1))
    return {"_error": err}
out = HERE / "runs" / arm; out.mkdir(parents=True, exist_ok=True)
for d in sorted(glob.glob(root + "/tasks/P*")):
    tid = os.path.basename(d); p = out / f"{tid}.json"
    if p.exists(): continue
    text, b = prompt(d); r = call(text); content = (((r.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
    m = re.search(r"\{.*\}", content, re.S)
    try: plan = json.loads(m.group(0)) if m else None
    except ValueError: plan = None
    p.write_text(json.dumps({"id": tid, "bullets": b, "plan": plan, "error": r.get("_error"), "content": content[:2500]}))
