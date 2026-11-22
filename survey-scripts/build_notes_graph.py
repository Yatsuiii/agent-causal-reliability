"""Build research/survey-notes/graph/extraction.json (notes, papers, themes, depths, claims) deterministically, then run graphify export.
Usage: python3 build_notes_graph.py <research_dir>   (research_dir holds survey-notes/, WORKING_CLAIMS.md, 2026-11-06-literature-survey-001/COVERAGE.jsonl)"""
import json, os, re, sys
B = sys.argv[1]; N = B + "/survey-notes"
cov = {}
for l in open(B + "/2026-11-06-literature-survey-001/COVERAGE.jsonl"):
    if l.strip():
        r = json.loads(l); k = r.get("id") or r.get("url") or r.get("repo")
        if k: cov[k.replace("arXiv:", "")] = r
nodes, edges = {}, []
def node(i, label, ft, src=""): nodes.setdefault(i, {"id": i, "label": label, "file_type": ft, "source_file": src})
def edge(a, b, rel, conf="EXTRACTED"): edges.append({"source": a, "target": b, "relation": rel, "confidence": conf, "confidence_score": 1.0 if conf == "EXTRACTED" else 0.6, "source_file": "", "weight": 1.0})
ids = re.compile(r"\b(2[0-9]{3}\.[0-9]{4,5})\b")
files = [os.path.join(r, f) for r, _, fs in os.walk(N) for f in fs if f.endswith(".md") and "/graph/" not in r]
for p in files:
    rel = os.path.relpath(p, N); txt = open(p).read(); node("note:" + rel, rel, "document", rel)
    for m in set(ids.findall(txt)):
        node("paper:" + m, f"{m} {cov.get(m, {}).get('title') or ''}".strip()[:90], "paper"); edge("note:" + rel, "paper:" + m, "mentions")
    for m in set(re.findall(r"\]\(([\w./-]+\.md)\)", txt)):
        t = os.path.normpath(os.path.join(os.path.dirname(rel), m))
        if os.path.exists(os.path.join(N, t)): edge("note:" + rel, "note:" + t, "links_to")
for pid, r in cov.items():
    if not ids.fullmatch(pid): continue
    node("paper:" + pid, f"{pid} {r.get('title', '')}"[:90], "paper")
    for t in re.findall(r"T\d|S", r.get("theme", "") or ""): node("theme:" + t, "Theme " + t, "document"); edge("paper:" + pid, "theme:" + t, "in_theme")
    d = r.get("depth", "?"); node("depth:" + d, "Depth " + d, "document"); edge("paper:" + pid, "depth:" + d, "read_depth")
for m in re.finditer(r"(?m)^## (C\d+)[^\n]*", open(B + "/WORKING_CLAIMS.md").read()): node("claim:" + m.group(1), m.group(0)[3:100], "document", "WORKING_CLAIMS.md")
for p in files:
    rel = os.path.relpath(p, N); txt = open(p).read()
    for c in set(re.findall(r"\bC([1-9])\b", txt)):
        if "claim:C" + c in nodes: edge("note:" + rel, "claim:C" + c, "relates_to_claim", "INFERRED")
edges = [e for e in edges if e["source"] in nodes and e["target"] in nodes]
os.makedirs(N + "/graph", exist_ok=True)
json.dump({"nodes": list(nodes.values()), "edges": edges, "hyperedges": [], "input_tokens": 0, "output_tokens": 0}, open(N + "/graph/extraction.json", "w"))
print(len(nodes), "nodes", len(edges), "edges")
