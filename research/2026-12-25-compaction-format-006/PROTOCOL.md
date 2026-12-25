# CMH2: does the comma-list effect show outside the Qwen family? (preregistered 2026-12-25)
Known before: CMF, CMG, CMH complete (Qwen3.5 9B and 4B). gpt-oss-20b (MXFP4, reasons first, effort low) reads the same 18 bans, label form, shared against one 'No' each: order 1 first (the harder one), then order 0. 72 calls, temperature 0, $0. Code: ../2026-12-25-compaction-format-005/cmh.py through run.py here.
Predictions: J1: shared is read as ALLOWED in at most 3 of 36, because this model reasons before it answers. J2: own: 0. J3: shared is FORBIDDEN in fewer cases than own.
Failure readings: J1 fails: the effect crosses families and survives some reasoning, and deserves a paid test. J1 and J2 met: the effect is one of small models without reasoning, and the advice is limited to them.
