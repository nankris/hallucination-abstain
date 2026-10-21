# 03: Low real-question baseline limits the "cost" test; 40% abstention on real questions

- **Evidence:** `results/summary.json`. Real accuracy is 28% plain (14/50) and 24% with the abstain prompt (12/50). The abstain prompt declined 20 of 50 real questions.
- **Why it matters:** with a 28% baseline, a real-accuracy loss can't go below −28 points, so the "loss < 20 points" criterion is easier to pass than it would be for a stronger model. The change is −4 pp [−14, +6] on n=50, too wide to say there's no cost. The 40% abstention on answerable questions is a substantive helpfulness cost that ordinary accuracy only partly shows.
- **Status:** Documented here. A follow-up should use a model or question set with a higher baseline (e.g. 60–80%) and report abstention on answerable questions as a first-class metric.
