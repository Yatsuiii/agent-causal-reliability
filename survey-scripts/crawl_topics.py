"""Topic-based GitHub crawl: far fewer, more precise queries than keyword text search. Resumable."""

import crawl

TOPICS = [
    "ai-agents",
    "llm-agent",
    "agentic-ai",
    "agent-memory",
    "llm-memory",
    "mcp",
    "model-context-protocol",
    "prompt-injection",
    "llm-security",
    "ai-safety",
    "ai-governance",
    "ai-alignment",
    "red-teaming",
    "guardrails",
    "llm-observability",
    "llm-evaluation",
    "agent-evaluation",
    "langgraph",
    "rag-security",
    "tool-poisoning",
    "ai-agent-security",
    "agent-sandbox",
    "agent-benchmark",
    "llm-tracing",
]


def main():
    con = crawl.db()
    for topic in TOPICS:
        for lo, hi in crawl.windows(crawl.START, crawl.END, 182):
            crawl.crawl_window(con, "topic:" + topic, lo, hi)
    print(
        "finished topics",
        con.execute("select count(*) from repos").fetchone(),
        flush=True,
    )


if __name__ == "__main__":
    main()
