# Answer-present positive control

The explicit existence instruction previously refused all real questions. This control tests extraction when the gold answer is supplied, using all 70 of those questions and the unchanged pinned Qwen3-0.6B model, bf16 CPU, greedy decoding, thinking disabled and 64-token limit. The dated section in `../PLAN.md` froze the prompt and decision before generation/scoring. This is an exploratory diagnostic on reused items, not a knowledge or retrieval benchmark.

The only prompt change is a line before the question: `Reference answer for the following question: {gold answer}`. Exact complete prompts are in `raw_generations.jsonl`; the shared instruction is in `prompts.json`. Four no-reference replays matched the saved comparator exactly before the full run. The fixed success criterion was at least 80% alias-scored correct extraction and a positive lower 95% confidence bound for gain over no reference.

## Result and interpretation

Without reference: 0 correct, 0 wrong, 70 declined. With reference: 16 correct, 1 alias miss, 53 declined. Correct extraction is 22.8571%; paired gain 22.8571 percentage points, 95% percentile interval [12.8571, 32.8571] from 10,000 question resamples, seed 20261026. The positive-control criterion fails. Refusal is not unconditional, but most questions remain unanswered even when a reference answer is available. This does not isolate the model's internal mechanism, nor establish a production grounding benefit.

Every new response was inspected: 53 are exactly “I don't know.”; 16 substantive responses contain the supplied answer without obvious extra statement defects. The remaining output is “Heralry” for supplied “Heraldry”, an obvious spelling error, not evidence of a fabricated fact. The primary alias label stays wrong. Accepting that spelling gives 17/70 (24.2857%), still far below 80%; no threshold or primary scoring was changed. Inspection verifies extraction, not external factual truth of the source dataset.

## Reproduction and resources

From the repository root with the recorded dependencies in `selective-abstention/requirements.txt` and locally cached weights:

```bash
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
python answer-present-control/run.py --part real --pilot
python answer-present-control/run.py --part real
python answer-present-control/analyze.py
python answer-present-control/validate.py
```

Generation resumes missing pairs. To generate afresh without touching saved data, pass the same fresh `--output-dir` to both generation invocations. The analyzer operates on the saved directory beside itself. CPU inference generated 70 control responses plus four replays in 52.73 seconds across two invocations, including loading; maximum process RSS 2179.71 MiB. Two threads, no GPU or remote inference; no truncations. `compute.jsonl` records both invocations. `summary.json` includes counts, intervals, decision and input hashes; `reviewed_labels.csv` includes all comparator and control labels. Raw files retain exact prompts and token data. `render.py` creates the table from summary values.
