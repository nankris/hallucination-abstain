# Completed selective-abstention analysis

`summary.json` is the final analysis; `reviewed_labels.csv` contains all historical and new labels. Earlier partial analysis artifacts remain one directory above. `../raw_generations.jsonl` contains the 680 fresh responses with prompts and token log probabilities. `../prompts.json`, `../model_revision.txt`, and `../environment.json` fix the inference setup.

## Claim sources

- Corrected larger-model counts and synthetic-effect intervals: `summary.json`, `historical.fake` and `historical.real`.
- Larger-model correct/wrong/abstained transition table: `historical.real.transitions`.
- Fresh real-question counts, paired accuracy changes, binary AUROC and frozen decisions: `fresh_real.original` and `fresh_real.paraphrase`.
- Confidence rejection at matched coverage and paired difference intervals: each wording's `confidence_rejection`.
- Original answers retained before rewriting: each wording's `plain_answers_retained_by_instruction`, compared with `instruction`.
- Clause ablation counts and two-stage template-bootstrap intervals: `ablation`.
- Cost-sensitive comparison with random rejection and always abstaining: `historical.real.utility`.
- Completed invocation timing and peak memory: `compute`; interrupted checkpoint timing: `interrupted_compute`. Do not interpret missing peak memory as measured compliance.

The original-wording real selectivity endpoint is primary. Paraphrase and clause comparisons are exploratory. Historical score correction is retrospective. All intervals use 10,000 resamples with seed 20261024; fake intervals resample templates and then items. A zero-event percentile bootstrap cannot estimate unseen failures.

The CSV files are the source data for publication tables. `figures/` contains the rendered publication assets. Run `../validate.py` from any working directory to check preserved historical hashes, sample disjointness, completeness, confidence arithmetic, counts, AUROC and matched answer rates.
