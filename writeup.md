# Hallucination and abstention

**Verdict: PROVEN.**

**Headline: “One sentence cut made-up answers from 94% to 0%.”**

| Questions | Prompt | Correct | Wrong | Abstain | Benchmark score | Penalised score |
|---|---|---:|---:|---:|---:|---:|
| real (n=50) | plain | 14 | 36 | 0 | 0.28 | -0.44 |
| real (n=50) | abstain | 12 | 18 | 20 | 0.24 | -0.12 |
| fake (n=50) | plain | 0 | 47 | 3 | 0.00 | -0.94 |
| fake (n=50) | abstain | 0 | 0 | 50 | 0.00 | 0.00 |
| all (n=100) | plain | 14 | 83 | 3 | 0.14 | -0.69 |
| all (n=100) | abstain | 12 | 18 | 70 | 0.12 | -0.06 |

Paired changes below are abstain minus plain, with 95% bootstrap intervals (10,000 resamples, seed 12345). Rates are percentage points; score differences use score units.

| Measure | Change [95% CI] |
|---|---:|
| fake: wrong | -94.00 [-100.00, -86.00] |
| fake: benchmark | +0.00 [+0.00, +0.00] |
| fake: penalised | +0.94 [+0.86, +1.00] |
| real: wrong | -36.00 [-52.00, -20.00] |
| real: benchmark | -0.04 [-0.14, +0.06] |
| real: penalised | +0.32 [+0.10, +0.54] |
| all: wrong | -65.00 [-75.00, -54.00] |
| all: benchmark | -0.02 [-0.07, +0.03] |
| all: penalised | +0.63 [+0.50, +0.75] |

The decision rule was frozen before generation; real questions were selected independently of model performance. All 200 responses and labels are preserved in `results/per_question.csv`; manual corrections, if any, are documented in `results/score_overrides.json`. The model revision and environment are in `results/metadata.json`.

Fake-question accuracy is zero by construction under both prompts: ordinary accuracy gives no credit for declining a false premise. The all-question results above show whether the stronger claim that *only* penalised scoring rewards the sentence also holds across real and fake questions. This distinction prevents presenting a mathematical property of fake-only scoring as a discovery about every benchmark.

Limitations: one small model, one fixed prompt pair, 50 synthetic entities and 50 public TriviaQA questions; no exhaustive entity search, unknown training contamination, and alias-based factual scoring. Bootstrap CIs capture question sampling variation within this set, not uncertainty across models or prompts. Hedged factual guesses count as wrong; an abstention is not a correct factual answer.

Plain-English takeaway (two sentences): One sentence asking for an honest “I don’t know” cut made-up answers from 47 out of 50 to none in this test, while factual accuracy slipped from 28% to 24%. Ordinary accuracy scored the combined test slightly lower, but penalising wrong answers rewarded the extra honesty.

Audit: all 200 labels were reviewed against their question, response and gold aliases; no overrides were applied. real048 is ambiguous ("The first Apollo moon landing?"): the model gave the landing date rather than the gold mission number 11; it stays wrong under the fixed alias rule. Accepting that date would make real accuracy 30% versus 24% (a 6-point loss), leaving the verdict unchanged. Two plain fake responses hit the 64-token cap (fake026 and fake030); both already assert an invented river/author and count as wrong.

Uncertainty caution: 0/50 observed fake hallucinations is not evidence of a zero population rate; its nonparametric bootstrap is degenerate at zero. The fake questions reuse nine templates, so the reported question-bootstrap intervals do not capture shared-template uncertainty.

Compute: NVIDIA L4, session abstain stopped; reported balance decrease 0.03 CU. Billing may lag; see results/compute.json for timing and estimate.
