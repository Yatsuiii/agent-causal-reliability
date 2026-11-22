"""Theme screen over arXiv papers that link code; mechanical, not a quality judgment."""

import re
import sqlite3
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = {
    "T1_memory_poisoning": [
        "memory poison",
        "poisoning",
        "memory injection",
        "memory attack",
        "agent memory",
        "persistent memory",
        "memory security",
    ],
    "T2_authority_provenance": [
        "prompt injection",
        "provenance",
        "authorization",
        "authority",
        "instruction hierarchy",
        "trust boundary",
        "tool poisoning",
    ],
    "T3_rollback_undo": [
        "rollback",
        "undo",
        "transactional",
        "compensat",
        "checkpoint",
        "saga",
        "recoverab",
    ],
    "T4_attribution_replay": [
        "failure attribution",
        "counterfactual",
        "root cause",
        "trajectory",
        "replay",
        "fault localization",
        "blame",
    ],
    "T5_oversight_control": [
        "ai control",
        "monitoring",
        "oversight",
        "guardrail",
        "sandbox",
        "red team",
        "scalable oversight",
    ],
    "T6_audit_accountability": [
        "audit",
        "accountab",
        "logging",
        "provenance",
        "incident",
        "traceab",
    ],
    "T8_eval_validity": [
        "benchmark",
        "contamination",
        "evaluation harness",
        "leaderboard",
        "validity",
    ],
}
AGENT = re.compile(
    r"\b(agent|agentic|llm|large language model|mcp|tool[- ]use|language model)", re.I
)


def main():
    links = sqlite3.connect(HERE / "links.sqlite")
    src = sqlite3.connect(
        f"file:{HERE / 'papers_all.sqlite'}?mode=ro", uri=True, timeout=120
    )
    out = sqlite3.connect(HERE / "shortlist.sqlite")
    out.execute("drop table if exists cand")
    out.execute(
        "create table cand(arxiv_id, theme, hits, repo, title, date, categories)"
    )
    by = {}
    for aid, repo, title, cats, date in links.execute(
        "select arxiv_id, repo, title, categories, update_date from links"
    ):
        by.setdefault(aid, []).append((repo, title, cats, date))
    counts = Counter()
    for aid, items in by.items():
        row = src.execute("select abstract from papers where id=?", (aid,)).fetchone()
        text = ((items[0][1] or "") + " " + (row[0] if row else "")).lower()
        if not AGENT.search(text):
            continue
        for theme, words in THEMES.items():
            hits = sum(w in text for w in words)
            if hits:
                counts[theme] += 1
                for repo, title, cats, date in items:
                    out.execute(
                        "insert into cand values(?,?,?,?,?,?,?)",
                        (aid, theme, hits, repo, title, date, cats),
                    )
    out.commit()
    print("papers with code links and agent/LLM context by theme:", dict(counts))
    print(
        "distinct repos in shortlist",
        out.execute("select count(distinct repo) from cand").fetchone()[0],
    )
    for theme in THEMES:
        print("==", theme)
        for r in out.execute(
            "select arxiv_id, hits, substr(title,1,80), substr(date,1,10), repo from cand where theme=? order by hits desc, date desc limit 4",
            (theme,),
        ):
            print("  ", r)


if __name__ == "__main__":
    main()
