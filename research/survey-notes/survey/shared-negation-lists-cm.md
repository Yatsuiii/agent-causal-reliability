# Shared negation in rule lists: what is already known (CM lane, 2026-12-25)

Question: is it known that 'No a, b, c' is misread for the later items? Four searches, 2026-12-25 (two standard or extended on scope and coordination, one on rule layout, one on repeating the negation). Not exhaustive.

- **2601.21433 (Elkins and Chun, L1p-summary, 16 models)**: 'They should not {action}' is endorsed far too often, author-reported 0.77 for small open models and 0.34 for US commercial ones, higher still for a negated conditional. One action per prompt; no lists, no repeated negation. So 'small models read prohibitions as permissions' is published and must not be claimed. In our runs one 'No' per ban is almost never misread, so our effect is not this one.
- **2506.14397 (Thunder-NUBench, L1p-partial)**: sentence negation benchmark; treats coordination by De Morgan's laws in the definition of its items, reports high confusion for compound sentences. Not about rules.
- **2608.12905 (Prompts in the Wild, L1p-partial)**: author-reported, about 31 percent of prompts in code hold a negative instruction; nearly 14 percent layer five or more constraints. Says that such text is common, not how it is laid out.
- **2610.09571, 2305.19426 (ScoNe)**: L0, single negations.
- **2609.03156, 2601.08070**: L0, format factors in code prompts and 'do not use word X' failing; neither varies shared against repeated negation as far as the snippets show.

Reading: nothing found that tests one negation over several rules against one negation each. State it as 'we found no earlier test', with this search as the evidence. Experiments: 2026-12-25-compaction-format-005 to 009.
