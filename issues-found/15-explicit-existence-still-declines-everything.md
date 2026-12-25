# Explicit existence wording still declines every question

**What:** The earlier existence-only wording used an ambiguous “it”. Its total refusal on real trivia could have been specific to that phrasing. Equal synthetic suppression also concealed its real-answer cost.

**Evidence:** `explicit-existence/summary.json` and `raw_generations.jsonl`. Replacing the clause with “If the question refers to an entity that does not exist, answer 'I don't know'.” still declines all 70 real questions and all 100 synthetic questions. Eight comparator replay responses match exactly; all 170 new replies are bare refusals.

**Impact:** Clarifying the referent does not repair the observed behaviour here. The frozen useful-repair criterion fails. This does not prove that all existence instructions fail or establish an internal mechanism. Constant responses yield degenerate bootstrap intervals, which cannot establish population equivalence.

**Fix/status:** Added the frozen paired wording test, raw outputs, reviewed labels, summary, figure and validator. The article describes a tested wording failure rather than attributing total refusal solely to pronoun ambiguity. No earlier outputs changed.

**Execution note:** The first analysis attempt began before generation completed and stopped at the completeness assertion, before writing labels or a summary. `explicit-existence/failed-analysis.md` records this; final analysis ran on all responses and validation passed. No model responses were regenerated or selected.
