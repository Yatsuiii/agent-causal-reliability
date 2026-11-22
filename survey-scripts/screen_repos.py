"""Mechanical theme screen over collected GitHub metadata. Not a quality judgment."""

import re
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("repos.sqlite")
THEMES = {
    "T1": [
        "memory poison",
        "memory injection",
        "poisoning",
        "memory attack",
        "memory security",
        "agent memory",
    ],
    "T2": [
        "prompt injection",
        "provenance",
        "authorization",
        "tool poisoning",
        "instruction hierarchy",
        "mcp security",
        "trust boundary",
    ],
    "T3": [
        "rollback",
        "undo",
        "transaction",
        "checkpoint",
        "compensat",
        "saga",
        "restore state",
        "time travel",
    ],
    "T4": [
        "failure attribution",
        "counterfactual",
        "replay",
        "root cause",
        "trajectory",
        "trace analysis",
        "debug",
    ],
    "T5": [
        "guardrail",
        "monitor",
        "oversight",
        "ai control",
        "sandbox",
        "red team",
        "policy enforcement",
    ],
    "T6": [
        "audit",
        "observability",
        "tracing",
        "logging",
        "accountab",
        "compliance",
        "governance",
    ],
    "T8": [
        "benchmark",
        "evaluation harness",
        "contamination",
        "leaderboard",
        "agent eval",
    ],
}
AGENT = re.compile(
    r"\b(agent|agentic|llm|mcp|langgraph|autogen|crewai|tool[- ]use)", re.I
)


def score(row, words):
    text = " ".join(filter(None, [row[1], row[3], row[0]])).lower()
    hits = sum(w in text for w in words)
    return hits if hits and AGENT.search(text) else 0


def main():
    src = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=60)
    con = sqlite3.connect(Path(__file__).with_name("screened.sqlite"))
    con.execute("drop table if exists screened")
    con.execute(
        "create table screened(full_name, theme, hits, stars, pushed, description)"
    )
    rows = src.execute(
        "select full_name, description, stars, topics, pushed, archived, fork from repos"
        " where archived=0 and fork=0"
    ).fetchall()
    for r in rows:
        for theme, words in THEMES.items():
            s = score((r[0], r[1], r[2], r[3]), words)
            if s:
                con.execute(
                    "insert into screened values(?,?,?,?,?,?)",
                    (r[0], theme, s, r[2], r[4], r[1]),
                )
    con.commit()
    print("eligible", len(rows))
    for theme in THEMES:
        n = con.execute(
            "select count(*) from screened where theme=?", (theme,)
        ).fetchone()[0]
        print(theme, n)


if __name__ == "__main__":
    main()
