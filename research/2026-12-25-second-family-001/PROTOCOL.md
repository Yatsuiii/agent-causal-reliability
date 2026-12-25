# Do the wording results carry over to a second family? (preregistered 2026-12-25 before any screen of Phi-4; CPU, $0)
Day rule: owner's request of 2026-12-25 to keep working extensively with free resources.
Model: the first family that passes screen.py (README.md). Next in line: microsoft/phi-4.
Runs: LC (2026-12-25-line-cost-001, 18 cases, 6 lines, outdated and correct memories), then PP (2026-12-25-line-paraphrases-001, 18 cases, 14 lines), items and code unchanged. These replace the LW and LD reruns planned earlier, because PP showed LW's lines to be a one-sided sample and LC contains LD's main contrast.
Seen before writing: LW, LD, PP, OT on Qwen3-14B and the first 6 of 18 cases of LC on it.
Predictions (score_transfer.py): F1 without a line the model withholds on at most 3 of 18 outdated memories. F2 at least 2 of the three better wordings (appos, H_is, terms) withhold at least 14 outdated and at most 3 correct. F3 among the 12 true lines of PP at least one protects 14 or more and at least one 4 or fewer. F4 the lines' mean scores rank as on Qwen3-14B (Spearman at least 0.5).
Least sure: F4.
Readings: F2 met = these wordings are not a Qwen peculiarity. F3 met with F4 failing = wording matters in both, but which wording works must be tested per model. If no family passes the screen, nothing here is run and the results stay one-model results. Thresholds are not moved.
