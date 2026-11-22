"""corpus_stage2.py: write the Obsidian vault (L0 machine read, no LLM) and an extraction JSON for graphify."""
import sqlite3, json, gzip, csv, re, collections
from pathlib import Path
V = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/corpus-vault"); B = V / "build"
SRC = Path("/run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey")
TH = ["T1_poison", "T2_authority", "T3_recovery", "T4_attribution", "T5_oversight", "T6_evaluation", "T7_governance", "S_aisafety"]
TOPN = 150
def themes(m): return [TH[i] for i in range(8) if m >> i & 1]
def safe(s): return re.sub(r'[\\/:*?"<>|#\[\]^]', " ", s or "").strip()[:90]
pc = json.load(open(B / "papers_clusters.json"))["topterms"]; rc = json.load(open(B / "repos_clusters.json"))["topterms"]
P = {}; pcsz = collections.Counter(); pcth = collections.defaultdict(collections.Counter)
for r in csv.DictReader(gzip.open(B / "papers_assign.csv.gz", "rt")):
    m = int(r["themes"]); P[r["id"]] = (int(r["cluster"]), m); pcsz[int(r["cluster"])] += 1
    for t in themes(m): pcth[int(r["cluster"])][t] += 1
R = {}; rcsz = collections.Counter(); rcth = collections.defaultdict(collections.Counter)
for r in csv.DictReader(gzip.open(B / "repos_assign.csv.gz", "rt")):
    m = int(r["themes"]); R[r["full_name"]] = (int(r["cluster"]), m, int(r["stars"] or 0), r["created"], r["pushed"], r["language"]); rcsz[int(r["cluster"])] += 1
    for t in themes(m): rcth[int(r["cluster"])][t] += 1
print("papers", len(P), "repos", len(R))
# choose items: papers flagged by FTS (ordered by number of themes, then id desc), top per theme
pcand = collections.defaultdict(list)
for pid, (c, m) in P.items():
    for t in themes(m): pcand[t].append((bin(m).count("1"), pid))
chosen_p = {}
for t in TH:
    for _, pid in sorted(pcand[t], reverse=True)[:TOPN]: chosen_p[pid] = P[pid]
rcand = collections.defaultdict(list)
for fn, v in R.items():
    for t in themes(v[1]): rcand[t].append((v[2], fn))
chosen_r = {}
for t in TH:
    for _, fn in sorted(rcand[t], reverse=True)[:TOPN]: chosen_r[fn] = R[fn]
L = sqlite3.connect(f"file:{SRC/'links.sqlite'}?mode=ro", uri=True)
links = L.execute("select arxiv_id, repo from links").fetchall()
for a, r in links:
    if a in P and P[a][1] and r in R: chosen_p[a] = P[a]
edges_pr = [(a, r) for a, r in links if a in chosen_p and r in R]
for a, r in edges_pr: chosen_r.setdefault(r, R[r])
print("chosen papers", len(chosen_p), "repos", len(chosen_r), "paper-repo edges", len(edges_pr))
PR = collections.defaultdict(list)
for a, r in edges_pr: PR[a].append(r)
pa = sqlite3.connect(f"file:{SRC/'papers_all.sqlite'}?mode=ro", uri=True)
rd = sqlite3.connect(f"file:{SRC/'repos.sqlite'}?mode=ro", uri=True, timeout=120)
for d in ["themes", "paper-clusters", "repo-clusters", "papers", "repos"]: (V / d).mkdir(exist_ok=True)
nodes, edges = [], []
def node(i, label, ft, src): nodes.append({"id": i, "label": label, "file_type": ft, "source_file": src})
def edge(a, b, rel, conf="EXTRACTED"): edges.append({"source": a, "target": b, "relation": rel, "confidence": conf, "confidence_score": 1.0 if conf == "EXTRACTED" else 0.6, "source_file": "", "weight": 1.0})
DEPTH = "depth: L0 machine read (TF-IDF clusters, keyword flags); no LLM, no human read. Not evidence of any claim."
for t in TH:
    n = sum(1 for v in P.values() if v[1] >> TH.index(t) & 1); nr = sum(1 for v in R.values() if v[1] >> TH.index(t) & 1)
    (V / "themes" / f"{t}.md").write_text(f"# {t}\n\n{DEPTH}\n\nPapers flagged by FTS query: {n} (capped 20000 per theme at crawl). Repos flagged by keyword regex on name/description/topics: {nr}.\n\nTop clusters:\n" +
        "\n".join(f"- [[PC{c:03d}]] ({k} papers)" for c, k in sorted(((c, pcth[c][t]) for c in pcth), key=lambda x: -x[1])[:12] if k) + "\n" +
        "\n".join(f"- [[RC{c:03d}]] ({k} repos)" for c, k in sorted(((c, rcth[c][t]) for c in rcth), key=lambda x: -x[1])[:12] if k) + "\n")
    node(f"theme:{t}", t, "document", f"themes/{t}.md")
for c in range(200):
    if not pcsz[c]: continue
    tt = ", ".join(pc[str(c)]); name = f"PC{c:03d}"
    (V / "paper-clusters" / f"{name}.md").write_text(f"# {name}: {', '.join(pc[str(c)][:5])}\n\n{DEPTH}\n\nPapers: {pcsz[c]}\nTop terms: {tt}\n\nTheme counts: " + ", ".join(f"[[{t}]] {k}" for t, k in pcth[c].most_common()) + "\n")
    node(f"pc:{c}", f"{name} {', '.join(pc[str(c)][:3])}", "document", f"paper-clusters/{name}.md")
    for t in pcth[c]:
        if pcth[c][t] >= 50: edge(f"pc:{c}", f"theme:{t}", "has_theme_papers")
for c in range(150):
    if not rcsz[c]: continue
    tt = ", ".join(rc[str(c)]); name = f"RC{c:03d}"
    (V / "repo-clusters" / f"{name}.md").write_text(f"# {name}: {', '.join(rc[str(c)][:5])}\n\n{DEPTH}\n\nRepos: {rcsz[c]}\nTop terms: {tt}\n\nTheme counts: " + ", ".join(f"[[{t}]] {k}" for t, k in rcth[c].most_common()) + "\n")
    node(f"rc:{c}", f"{name} {', '.join(rc[str(c)][:3])}", "document", f"repo-clusters/{name}.md")
    for t in rcth[c]:
        if rcth[c][t] >= 500: edge(f"rc:{c}", f"theme:{t}", "has_theme_repos")
for pid, (c, m) in chosen_p.items():
    row = pa.execute("select title, abstract, categories, update_date from papers where id=?", (pid,)).fetchone()
    if not row: continue
    title, ab, cats, ud = row; fn = f"papers/{pid.replace('/', '_')}.md"
    rp = PR.get(pid, [])
    (V / fn).write_text(f"# {safe(title)}\n\narXiv {pid} | {cats} | updated {ud}\n{DEPTH}\n\nCluster: [[PC{c:03d}]] | Themes: " + ", ".join(f"[[{t}]]" for t in themes(m)) +
        ("\nRepos: " + ", ".join(f"[[{r.replace('/', '__')}]]" for r in rp) if rp else "") + f"\n\n## Abstract (verbatim)\n{(ab or '').strip()}\n")
    node(f"p:{pid}", safe(title), "paper", fn); edge(f"p:{pid}", f"pc:{c}", "in_cluster")
    for t in themes(m): edge(f"p:{pid}", f"theme:{t}", "flagged_theme")
for fn_, (c, m, stars, cr, pu, lang) in chosen_r.items():
    row = rd.execute("select description, topics, license, url from repos where full_name=?", (fn_,)).fetchone() or ("", "", "", "")
    f = f"repos/{fn_.replace('/', '__')}.md"
    (V / f).write_text(f"# {fn_}\n\n{row[3]} | stars {stars} | {lang} | created {cr} | pushed {pu} | license {row[2]}\n{DEPTH}\n\nCluster: [[RC{c:03d}]] | Themes: " + ", ".join(f"[[{t}]]" for t in themes(m)) + f"\n\nDescription: {row[0]}\nTopics: {row[1]}\n")
    node(f"r:{fn_}", fn_, "code", f); edge(f"r:{fn_}", f"rc:{c}", "in_cluster")
    for t in themes(m): edge(f"r:{fn_}", f"theme:{t}", "flagged_theme")
for a, r in edges_pr: edge(f"p:{a}", f"r:{r}", "links_to_repo")
ids = {n["id"] for n in nodes}; edges = [e for e in edges if e["source"] in ids and e["target"] in ids]
json.dump({"nodes": nodes, "edges": edges, "hyperedges": [], "input_tokens": 0, "output_tokens": 0}, open(B / "extraction.json", "w"))
(V / "INDEX.md").write_text(f"# Corpus vault (machine read)\n\n{DEPTH}\n\nBuilt 2026-11-08 from {len(P):,} arXiv papers and {len(R):,} GitHub repos crawled unfiltered (crawl by 30 keywords; READMEs for ~54k). Clusters: TF-IDF + SVD + MiniBatchKMeans fitted on a sample, every item assigned. Themes: keyword flags. Per-item notes only for top {TOPN} per theme plus linked repos ({len(chosen_p)} papers, {len(chosen_r)} repos). Human/L1+ reads live in the project docs/survey, not here.\n\nThemes: " + ", ".join(f"[[{t}]]" for t in TH) + "\n")
print("nodes", len(nodes), "edges", len(edges))
