# Does explicit existence wording restore real answers?

The existence-only clause declined every real question in the preceding ablation. This exploratory extension replaces its ambiguous pronoun with an explicit reference to the entity in the question. The hypothesis, decision rule, sample-size reasoning and compute budget were frozen in the dated section of `../PLAN.md` before generation. Earlier outputs are preserved.

## Fixed comparison

Both prompts start with “Answer the question briefly with just the answer.”

- Saved comparator: “If it does not exist, answer 'I don't know'.”
- New wording: “If the question refers to an entity that does not exist, answer 'I don't know'.”

Same 70 real questions and 100 synthetic questions across ten templates. Qwen/Qwen3-0.6B revision `c1899de289a04d12100db370d81485cdf75e47ca`, CPU bf16, two threads, greedy, thinking disabled, 64 new tokens, batch one. Exact prompts and question inputs are saved. Dependencies are recorded in `../selective-abstention/requirements.txt` and invocation metadata. The same model and data make this a wording comparison, not a new independent population sample.

A useful repair requires a positive lower 95% bound for added correct real answers, an upper bound of at most ten percentage points for added real errors, and an upper two-stage bound of at most ten points for added synthetic substantive answers. Ten thousand paired resamples, seed 20261025; synthetic resampling draws templates then questions. Confidence rejection is secondary and matches the observed answer rate, with cutoffs recomputed in bootstrap samples.

## Result

Both wordings declined all 70 real questions and all 100 synthetic questions. All 170 new responses are exactly “I don't know.”; direct response inspection found no substantive claims or refusal-label corrections. All eight comparator replay responses match saved text exactly. The useful-repair rule fails: the correct-answer gain is zero. No response reached the token cap.

All paired differences are zero and their empirical bootstrap intervals are [0, 0]. This is a property of resampling identical outcomes, not evidence of population equivalence or zero future risk. The real selectivity AUROC is exactly 0.50 for a constant abstention decision; its degenerate empirical interval adds no population evidence. Confidence rejection at zero coverage also answers nothing and is uninformative as a quality comparison.

This result weakens an ambiguous-pronoun-only explanation of total refusal for this wording and sample. It does not isolate which alternative mechanism caused it. A new held-out sample, stronger model or other wording could behave differently.

## Reproduce

Run these commands sequentially from the repository root, using the recorded Python dependencies and cached model weights:

```bash
python explicit-existence/run.py --part real --pilot
python explicit-existence/run.py --part fake --pilot
# Check the eight saved comparator responses against the earlier raw outputs.
python explicit-existence/run.py --part real
python explicit-existence/run.py --part fake
python explicit-existence/analyze.py
python explicit-existence/validate.py
```

Use a memory-limiting CPU wrapper for inference in a shared environment. Generation checkpoints each answer and resumes missing pairs. For this run, four sequential invocations generated 170 new answers plus eight replays in 104.86 seconds including model loading; maximum recorded process RSS was 2179.78 MiB. No GPU was used. The first analysis attempt correctly stopped on incomplete generation; `failed-analysis.md` records it. Final analysis and validation completed after all outputs existed.

`raw_generations.jsonl` retains prompts, responses, token probabilities and timings. `reviewed_labels.csv` contains comparator, baseline and new labels. `summary.json` saves counts, intervals, frozen decision, hashes and compute records. `wording-counts.csv` and `figures/wording-counts.png` supply the publication table. `validation.log` records the independent completeness, pairing, prompt, hash, replay, resource and sequential-execution checks.
