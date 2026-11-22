"""corpus_stage1.py: machine read of ALL papers and ALL repos (no LLM): theme flags, TF-IDF + SVD + MiniBatchKMeans fitted on a sample, every item assigned to a cluster.
Outputs (resumable) in the vault build dir: papers_assign.csv.gz, repos_assign.csv.gz, papers_clusters.json, repos_clusters.json."""
import sqlite3, json, re, gzip, csv, time, random, pickle, sys
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import MiniBatchKMeans
from sklearn.preprocessing import normalize
B = Path("/run/media/Yatsuiii/Windows-SSD/Users/lenovo/corpus-vault/build"); B.mkdir(parents=True, exist_ok=True)
SRC = Path("/run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
THEMES = ["T1_poison", "T2_authority", "T3_recovery", "T4_attribution", "T5_oversight", "T6_evaluation", "T7_governance", "S_aisafety"]
FTSQ = {
 "T1_poison": '(poison* OR injection OR backdoor OR hijack*) AND agent* AND (memory OR persistent OR skill*)',
 "T2_authority": '(delegation OR authority OR privilege OR capabilit*) AND agent* AND (provenance OR "trust boundary" OR attestation OR "information flow" OR "least privilege")',
 "T3_recovery": '(rollback OR undo OR retract* OR supersed* OR stale OR recover* OR repair OR checkpoint*) AND agent* AND (memory OR state)',
 "T4_attribution": '(failure OR "root cause" OR attribution OR debugging) AND agent* AND (trajector* OR trace* OR counterfactual OR replay)',
 "T5_oversight": '(oversight OR monitor* OR control OR "human in the loop") AND agent* AND (safety OR sabotage OR misalign* OR approval)',
 "T6_evaluation": '(judge OR benchmark OR evaluat*) AND agent* AND (reliab* OR validity OR contamination OR "label noise")',
 "T7_governance": '(governance OR regulat* OR liability OR "EU AI Act" OR accountab* OR audit*) AND (agent* OR agentic)',
 "S_aisafety": '("evaluation awareness" OR sandbag* OR scheming OR "alignment faking" OR "reward hacking" OR deception OR interpretab*) AND (agent* OR model*)'}
REPOKW = {
 "T1_poison": r"poison|injection|backdoor|hijack|jailbreak|malicious|attack",
 "T2_authority": r"delegat|authoriz|permission|privilege|capabilit|provenance|attest|identity|oauth|access control",
 "T3_recovery": r"rollback|undo|checkpoint|restore|recover|stale|snapshot|revert|memory",
 "T4_attribution": r"trac(e|ing)|observab|replay|debug|attribution|root cause|telemetry|audit log",
 "T5_oversight": r"oversight|guardrail|monitor|safety|approval|human.in.the.loop|sandbox|policy|firewall",
 "T6_evaluation": r"benchmark|eval|judge|leaderboard|harness",
 "T7_governance": r"governance|compliance|audit|regulat|eu ai act|nist|owasp|standard",
 "S_aisafety": r"alignment|scheming|deception|reward hack|interpretab|red.?team|sandbag"}
def tok_url(s): return re.sub(r"[-_/.]+", " ", s or "")
# ---------- PAPERS ----------
def papers():
    if (B / "papers_assign.csv.gz").exists(): log("papers: done already"); return
    log("papers: theme flags via FTS")
    f = sqlite3.connect(f"file:{SRC/'papers_fts.sqlite'}?mode=ro", uri=True, timeout=60); flags = {}
    for i, t in enumerate(THEMES):
        n = 0
        for (pid,) in f.execute("select id from docs where docs match ? order by rank limit 20000", (FTSQ[t],)):
            flags[pid] = flags.get(pid, 0) | (1 << i); n += 1
        log("  theme", t, n)
    f.close()
    con = sqlite3.connect(f"file:{SRC/'papers_all.sqlite'}?mode=ro", uri=True, timeout=60)
    total = con.execute("select count(*) from papers").fetchone()[0]; log("papers total", total)
    random.seed(0)
    sample = []
    for k, (pid, title, ab) in enumerate(con.execute("select id, title, abstract from papers")):
        if random.random() < 150000 / total: sample.append(((title or "") + " " + (title or "") + " " + (ab or ""))[:2500])
    log("sample", len(sample))
    vec = TfidfVectorizer(max_features=50000, min_df=5, max_df=0.5, stop_words="english", sublinear_tf=True, dtype=np.float32)
    X = vec.fit_transform(sample); log("tfidf", X.shape)
    svd = TruncatedSVD(128, n_iter=4, random_state=0); Z = normalize(svd.fit_transform(X)); log("svd done")
    km = MiniBatchKMeans(200, batch_size=8192, n_init=3, random_state=0, max_iter=60).fit(Z); log("kmeans done")
    terms = np.array(vec.get_feature_names_out()); centers = km.cluster_centers_ @ svd.components_
    topterms = {c: terms[np.argsort(-centers[c])[:12]].tolist() for c in range(200)}
    out = gzip.open(B / "papers_assign.csv.gz", "wt", newline=""); w = csv.writer(out); w.writerow(["id", "cluster", "themes", "month"])
    buf = []; ids = []; done = 0
    def flush():
        nonlocal buf, ids, done
        if not buf: return
        Zb = normalize(svd.transform(vec.transform(buf))); lab = km.predict(Zb)
        for pid, c in zip(ids, lab):
            m = pid[:4] if re.match(r"^\d{4}\.", pid) else ""
            w.writerow([pid, int(c), flags.get(pid, 0), m])
        done += len(ids); buf = []; ids = []
        if done % 100000 < 5000: log("  assigned", done)
    for pid, title, ab in con.execute("select id, title, abstract from papers"):
        buf.append(((title or "") + " " + (title or "") + " " + (ab or ""))[:2500]); ids.append(pid)
        if len(buf) >= 20000: flush()
    flush(); out.close()
    json.dump({"topterms": topterms}, open(B / "papers_clusters.json", "w")); log("papers done", done)
# ---------- REPOS ----------
def repos():
    if (B / "repos_assign.csv.gz").exists(): log("repos: done already"); return
    con = sqlite3.connect(f"file:{SRC/'repos.sqlite'}?mode=ro", uri=True, timeout=120)
    total = con.execute("select count(*) from repos").fetchone()[0]; log("repos total", total)
    def text(r): fn, d, tp, lang = r[0], r[1], r[2], r[3]; return (tok_url(fn) + " " + tok_url(fn) + " " + (d or "") + " " + tok_url(str(tp or "")) + " " + (lang or ""))[:1200]
    random.seed(1); sample = []
    for r in con.execute("select full_name, description, topics, language from repos"):
        if random.random() < 250000 / total: sample.append(text(r))
    log("sample", len(sample))
    vec = TfidfVectorizer(max_features=40000, min_df=5, max_df=0.4, stop_words="english", sublinear_tf=True, dtype=np.float32)
    X = vec.fit_transform(sample); log("tfidf", X.shape)
    svd = TruncatedSVD(100, n_iter=4, random_state=1); Z = normalize(svd.fit_transform(X)); log("svd done")
    km = MiniBatchKMeans(150, batch_size=8192, n_init=3, random_state=1, max_iter=60).fit(Z); log("kmeans done")
    terms = np.array(vec.get_feature_names_out()); centers = km.cluster_centers_ @ svd.components_
    topterms = {c: terms[np.argsort(-centers[c])[:12]].tolist() for c in range(150)}
    pat = {t: re.compile(REPOKW[t], re.I) for t in THEMES}
    out = gzip.open(B / "repos_assign.csv.gz", "wt", newline=""); w = csv.writer(out); w.writerow(["full_name", "cluster", "themes", "stars", "created", "pushed", "language"])
    buf = []; rows = []; done = 0
    def flush():
        nonlocal buf, rows, done
        if not buf: return
        lab = km.predict(normalize(svd.transform(vec.transform(buf))))
        for r, c in zip(rows, lab):
            fn, d, tp, lang, stars, cr, pu = r
            blob = ((fn or "") + " " + (d or "") + " " + str(tp or ""))
            mask = 0
            for i, t in enumerate(THEMES):
                if pat[t].search(blob): mask |= 1 << i
            w.writerow([fn, int(c), mask, stars, (cr or "")[:7], (pu or "")[:7], lang or ""])
        done += len(rows); buf = []; rows = []
        if done % 200000 < 20000: log("  assigned", done)
    for r in con.execute("select full_name, description, topics, language, stars, created, pushed from repos"):
        buf.append(text(r)); rows.append(r)
        if len(buf) >= 20000: flush()
    flush(); out.close()
    json.dump({"topterms": topterms}, open(B / "repos_clusters.json", "w")); log("repos done", done)
if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("both", "papers"): papers()
    if which in ("both", "repos"): repos()
