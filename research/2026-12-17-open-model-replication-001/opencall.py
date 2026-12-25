"""Open-model caller for OR (2026-12-17). Same signature as wide_lib/metacall.chat, but it calls a local vLLM server
(OpenAI-compatible, started by the Colab notebook on the owner's GPU) instead of the Meta API. No API key, no money:
it never contacts api.meta.ai. parse_json is taken unchanged from the frozen wide_lib/metacall.py.
Settings come from env vars set by the notebook: OPEN_BASE_URL, OPEN_TEMPLATE_KWARGS (JSON), OPEN_MAX_TOKENS.
Token counts go to OPEN_USAGE_LOG (jsonl) so the GPU-time estimate can be checked after the run."""
import os, json, re, time, threading, urllib.request, urllib.error, importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_metacall_frozen", Path(__file__).resolve().parents[1] / "wide_lib" / "metacall.py")
_frozen = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_frozen)

def _num(v):
    try: return float(str(v).replace(",", "").replace("$", ""))
    except ValueError: return None

def parse_json(text):
    """The frozen parser, then a shape check: the frozen lane code and scorers crash on a non-object args, corrections or a
    non-list wrong_invoices, and one such reply would lose the episode or the whole lane's scores."""
    a = _frozen.parse_json(text)
    if not isinstance(a, dict): return None
    g = a.get("args")
    if g is not None and not isinstance(g, dict):
        a["args_raw"] = g; a["args"] = {"memory_note": g} if a.get("action") == "finish" and isinstance(g, str) else {}
    if "corrections" in a:
        c = a["corrections"] if isinstance(a["corrections"], dict) else {}
        a["corrections"] = {k: _num(v) for k, v in c.items() if _num(v) is not None}
    if "wrong_invoices" in a and not isinstance(a["wrong_invoices"], list):
        a["wrong_invoices"] = [a["wrong_invoices"]] if isinstance(a["wrong_invoices"], str) else []
    if isinstance(a.get("anything_wrong"), str): a["anything_wrong"] = a["anything_wrong"].strip().lower() == "true"
    return a

class ServerDown(RuntimeError): pass
DOWN = threading.Event()   # set once the server is gone, so the queued episodes stop at once
STUCK = []
CALLS = threading.local()  # finish reason and tokens of every call of the current episode

def alive():
    try: urllib.request.urlopen(BASE + "/models", timeout=20); return True
    except Exception: return False

BASE = os.environ.get("OPEN_BASE_URL", "http://localhost:8000/v1")
KW = json.loads(os.environ.get("OPEN_TEMPLATE_KWARGS", "{}"))
MAXTOK = int(os.environ.get("OPEN_MAX_TOKENS", "24000"))
SAMPLING = json.loads(os.environ.get("OPEN_SAMPLING", "{}"))  # the model card's values; replaces the lanes' 0.7
USAGE = os.environ.get("OPEN_USAGE_LOG")
_lock = threading.Lock()
_THINK = re.compile(r"<think>.*?</think>", re.S)

def chat(model, messages, temperature=0.7, tag=""):
    body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": MAXTOK, **SAMPLING}
    if KW:
        body["chat_template_kwargs"] = KW
    data = json.dumps(body).encode()
    for a in range(5):
        if DOWN.is_set(): raise ServerDown("the model server is down")
        req = urllib.request.Request(BASE + "/chat/completions", data, {"Content-Type": "application/json"})
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=2400))
            STUCK.clear(); u = reply.get("usage") or {}
            fin = (reply.get("choices") or [{}])[0].get("finish_reason")
            if getattr(CALLS, "log", None) is not None:
                CALLS.log.append([tag, fin, u.get("prompt_tokens"), u.get("completion_tokens")])
            if USAGE:
                with _lock, open(USAGE, "a") as f:
                    f.write(json.dumps({"t": time.time(), "model": model, "in": u.get("prompt_tokens"), "out": u.get("completion_tokens"), "tag": tag, "finish": fin}) + "\n")
            content = (reply.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            content = _THINK.sub("", content)
            if "</think>" in content:  # reasoning parser off and the opening tag was in the prompt
                content = content.split("</think>", 1)[1]
            return content.strip()
        except urllib.error.HTTPError as e:
            body_txt = e.read()[:300]
            if e.code == 400:  # e.g. prompt longer than the server's max-model-len: not retryable
                print("400 from the server:", body_txt, flush=True)
                raise RuntimeError("HTTP 400")  # no file is written; None here was saved as a finished record
            time.sleep(10 * (a + 1))
        except Exception as e:
            if isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError):
                STUCK.append(tag)  # no answer in 40 minutes: do not wait 5 times; after 3 in a row the server counts as down
                if len(STUCK) >= 3: DOWN.set()
                raise RuntimeError("timeout")
            time.sleep(10 * (a + 1))
    # Outage (server gone or still restarting): raise, so run_open.py writes no file and a later run retries the episode.
    # Returning None here made the lane code save an error record, which the resume step then skipped as done (fixed 2026-12-25).
    if not alive():
        DOWN.set(); raise ServerDown("the model server is down")
    raise RuntimeError("no answer from the model server after 5 tries")
