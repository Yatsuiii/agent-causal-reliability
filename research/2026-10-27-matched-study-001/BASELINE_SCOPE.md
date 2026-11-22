# Pre-inference baseline scope correction

The selected final question explicitly names one order. Source inspection shows
the active store also contains other orders. The original frozen extractor scans
the entire store without entity scoping, so it is not the strongest realistic
alternative for this question. Preserve baseline.py/DESIGN_FREEZE.json unchanged.

Before any model answer or baseline output is evaluated, add baseline_v2.py: parse
the one explicit order ID from the user request and retain only records mentioning
that ID (or matching structured order_id). Apply the unchanged frozen extractor to
those records. Abstain if the request has zero/multiple order IDs. This uses actor-
visible query/records only, never evaluator values or faulty-root IDs.

This correction occurred after source-fact inspection, so it is disclosed exposed-
case engineering, not blind baseline development or held-out testing. Do not tune
regexes or values. Retain and report original unscoped baseline alongside v2;
v2 is the primary realistic baseline frozen before native registration/generation.
The study contrast, fields, limits, case and model policy remain unchanged.
