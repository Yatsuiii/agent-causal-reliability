#!/bin/bash
# After the topic crawl ends, resume the earlier keyword text-search crawl (unfiltered, resumable).
cd /run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey
while pgrep -f "crawl_topics.py" >/dev/null; do sleep 120; done
python3 -u crawl.py > crawl_keywords2.log 2>&1
