# Overnight plan (written 2026-11-07, user asleep; hourly heartbeat, few batched turns)

Authorization in force: Fireworks promo-credit model calls only; no own-money spend; no commits, pushes, publishing or deletions; GitHub crawl stays
UNFILTERED; do not touch the StillHere hackathon worker or its files.

Running unattended (all resumable):
- GitHub topic crawl (crawl_topics.py) then keyword crawl (chain.sh), repos in claude_scratch/lit_survey/repos.sqlite.
- repo_detail.py (two workers): metadata + README for the 78,756 arXiv-linked repos, about 2,900 API calls/hour, repo_detail.sqlite.
- MemForm repair judge for muse-spark-open (judge/); then MemForm OUTCOME.md.
- 2026-11-07-repeats-and-models-001/overnight.sh: preregistered repeats (temperature 0.7, 3 runs) for kimi-k3 and muse-spark-open and one run of
  glm-5p3 and deepseek-v4p1-flash on the stale and opposite-error arms (about 600 calls). Score with score_arm.py.

When woken, in order: (1) job health and restarts; (2) MemForm outcome (original predictions as written, amended judge predictions separately,
read a judge sample); (3) score the repeats batch against its frozen predictions; (4) README-backed shortlist and L1 reads once repo_detail has
a few thousand READMEs; (5) update WORKING_CLAIMS.md and the journal.
Not started, needs the user: independent adjudication of ambiguous labels; deciding the final paper claim; any publishing or cleanup of working files
(survey databases are about 2.3 GB, 73 GB free on the partition; cleanup per the user's rule only after the survey notes are saved).
