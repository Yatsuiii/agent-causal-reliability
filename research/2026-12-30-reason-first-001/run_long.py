"""Resume Gemma's run with a longer client timeout. hc7.post gives up after 20 minutes, and an answer near the 3000 token limit takes longer with four slots. Same items, seeds and settings as hc8.py run gemma."""
import json, os, urllib.request
import hc8
def post(path, body):
    q = urllib.request.Request(os.environ["URL"] + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=5400).read())
hc8.post = post
hc8.run("gemma", json.loads((hc8.HERE / "items_HC8_gemma.json").read_text()), hc8.HERE / "runs/gemma.jsonl")
