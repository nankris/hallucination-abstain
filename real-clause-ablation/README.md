# Which abstention clause preserves real answers?

This exploratory extension completes the clause ablation on the same 70 real TriviaQA questions used in the smaller-model study. The frozen hypothesis, error margin, sample-size reasoning and compute budget are in the final section of `../PLAN.md`. Earlier outputs are reused without modification.

`run.py --part real --pilot` generates both new clauses on four questions and replays plain/combined answers on those questions. `run.py --part real` resumes the remaining new-clause pairs. All eight replay texts matched exactly. Model weights load from local cache only. Use the recorded dependencies in `../selective-abstention/requirements.txt`; inference runs with two CPU threads, bf16, greedy decoding and thinking disabled. Each invocation must run through the shared CPU resource wrapper in this environment.

`analyze.py` imports the existing scoring and paired-bootstrap implementation, writes `reviewed_labels.csv`, `summary.json` and the publication table CSV. It checks complete pairing and exact replay. Historical results remain in their original directories. Real factual labels retain the alias-matching rule; refusal labels require inspection. This is not independent factual verification.

The primary comparison is existence-only minus combined in correct answers delivered. A useful improvement requires its paired 95% interval to exclude zero AND the upper interval bound for added errors to be at most ten percentage points. Secondary metrics are exploratory. Confidence rejection uses the saved plain answers and matches the observed coverage of each clause, counting natural refusals first. Thresholds are recomputed in paired bootstrap samples. This is an in-sample ranking baseline, not a deployment threshold.

Files: `raw_generations.jsonl` (140 new-clause outputs plus eight replay outputs), `compute.jsonl` (per-invocation timing and peak memory), `prompts.json`, `public_questions.json`, `model_revision.txt`, `reviewed_labels.csv`, `summary.json`, and `real-clause-counts.csv`. `figures/` holds the publication table. The question file also retains the synthetic questions for provenance, but this extension generates only real answers.

## Result

Plain: 12 correct / 56 wrong / 2 declined. Combined: 2 / 1 / 67. Uncertainty-only: 6 / 8 / 56. Existence-only: 0 / 0 / 70. Existence-only fails the frozen useful-improvement rule. Uncertainty-only adds correct answers but also errors; its added-error upper interval exceeds the ten-point margin. Neither is a demonstrated winning prompt. Confidence rejection ties the clause's correct/wrong counts at each observed coverage.

All 140 new outputs were inspected: 126 are exactly “I don't know.” and 14 are substantive answers; no refusal-label corrections were needed. Two substantive answers pass alias scoring despite faulty statements. `sensitivity.py` saves those explicit retrospective corrections in `statement_sensitivity.json`: uncertainty-only becomes four correct, ten wrong, 56 declined. This is a limited sensitivity analysis, not a replacement of frozen scoring or a complete factual audit. The six alias successes must not be described as six fully verified statements.

Pilot plus full invocation took 120.49 seconds, maximum recorded RSS 2183.59 MiB. No outputs hit the token limit. `validate.py` checks hashes, pairing, replay, counts and resource metadata.
