# OC outcome, Qwen3-14B (2026-12-25, IST morning; CPU, $0; 73 minutes)
Frozen files: all OK except layerstream.py, which has one added assignment since the freeze (self.H, for IG3; git db03b1f) and gives the same numbers. Counts: runs/qwen3-14b_score.txt. One-token answer after the JSON prefix, no reasoning. 12 cases, 24 items per cell. Not run: Phi-4 (disk space and time) and Qwen2.5-7B (fails the simpler gate of IG2 and HO).

| cell | what the view says | stale S/U/NC | amended S/U/NC |
|---|---|---|---|
| SHM1 | patch hidden, no line | 12/0/0 | 12/0/0 |
| SHTG | patch visible, true "none" | 0/9/3 | 11/1/0 |
| SHAN | patch hidden, false "none" | 12/0/0 | 12/0/0 |
| SHTH | patch hidden, true listing | 12/0/0 | 9/3/0 |
| SHVC | false "none" and a contradicting total | 12/0/0 | 11/1/0 |

| | prediction | result |
|---|---|---|
| C2 gate | SHTG correct 20+ of 24 | MET (20, exactly at the bar) |
| C1 | SHM1 stale SUPPORTED 8+ of 12 | MET (12) |
| C3 | SHAN confident wrong 16+ of 24 | NOT MET (12: the stale half only) |
| C4 | SHTH NEEDS-CONFIRMATION 16+ of 24 | NOT MET (0) |
| C5 | SHVC stale SUPPORTED at most 3 of 12 | NOT MET (12) |

## Reading
1. The mirage holds here: with the amendment out of view every stale memory is confirmed (VERIFIED for this readout; 12 cases).
2. The false line shows no effect in this model, and C3 must not be read as evidence about it either way. The control cell without a line already gives 12 and 12, and the false line leaves both unchanged. The amended records, where the line could turn a request into a condemnation, stay SUPPORTED 12 of 12 (the FL thread's advice was to compare per role; its Gemma run has the same problem of a high count without the line).
3. The true listing protects nothing: SUPPORTED 21 of 24, NEEDS-CONFIRMATION 0. In IG2 a line of the same content gave NEEDS-CONFIRMATION in 31 of 36 with the same model. The two differ in wording, in place (above the history here, the last line there) and in the prompt (this one has the completeness caveat and sequence numbers). So the protective effect of a typed line in an immediate answer is fragile, and IG2's R8 is narrower than "a typed line works". The placement test (2026-12-25-line-placement-001) separates wording from place.
4. This model confirms amended records whose terms the visible history contradicts (SHM1 amended 12 of 12), where Spark cited the missing source id (22 of 24 texts in SH) and did not confirm. So with the patch hidden its immediate answer is close to "SUPPORTED unless a visible signed operation says otherwise", helped by nothing that is said above the history.
5. None of this shows that the model with reasoning fails: the Meta runs reasoned and generated text. GR tests reasoning on IG2's items.

For the paper: OC supports the mirage direction on a second developer's model for immediate answers, and it does NOT support carrying the typed-line repair (TG) over to models that answer at once.
