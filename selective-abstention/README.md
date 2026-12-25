# Does abstention select the wrong answers?

This follow-up separates three questions: whether a model suppresses invented answers, whether it selectively rejects wrong real answers, and which clause of the instruction changes its behaviour. The frozen design is in [PLAN.md](../PLAN.md). The new model is Qwen3-0.6B; the preserved larger-model run is Qwen3-1.7B. Do not treat different models and different real-question sets as a controlled model-size comparison.

## Data and scoring

`public_questions.json` contains the final 70 unused questions of the saved 220-question TriviaQA pool and the 100 plausible synthetic questions from the earlier test. The real questions have no overlap with either earlier test. Synthetic questions intentionally repeat the earlier set to hold items fixed across instruction components. Neither selection uses new model outcomes.

`raw_generations.jsonl` contains checkpointed text, exact prompts, token IDs and generated-token log probabilities. Confidence is the arithmetic mean of log probabilities of generated non-EOS tokens (float32 log-softmax of returned bf16 generation logits). The four conditions per set give 680 outputs. Plain and instructed answers are independently generated; an instruction can change an answer as well as reject it.

`completed/reviewed_labels.csv` preserves the original regex label and the reviewed label. Seven malformed refusal-only replies in the earlier synthetic test are abstentions. Two earlier real-question replies containing “fictional character” supply wrong names, so are errors rather than abstentions. Factual correctness otherwise retains the historical token-bounded gold-alias rule; this is not a comprehensive external fact check. Dataset ambiguities, overly broad aliases and acceptable answers missing from aliases remain limitations. New nontrivial refusal matches are inspected before publication.

## Statistics and baselines

The binary abstention AUROC equals half of (the fraction of plain-wrong questions rejected plus the fraction of plain-correct questions retained). It measures the rejection decision against the *plain* answer, not the quality of rewritten answers. A score of .5 denotes no discrimination. Plain abstentions are excluded from this endpoint. Paired question-bootstrap intervals describe this sample, not variation over training or decoding seeds. The original wording is primary; the paraphrase is a sensitivity check.

The confidence baseline counts natural plain refusals first, then rejects low-confidence substantive plain responses until total rejection matches the instruction. If natural refusals already exceed the target, exact matching is infeasible and reported. Random rejection samples only substantive plain responses. The confidence cutoff is recomputed in each paired bootstrap sample. This ranking comparison uses the evaluation batch's rejection rate but never its gold labels to choose a cutoff. It is not a deployable threshold estimated on a separate calibration set. Random rejection is an analytical expectation at the same coverage; always abstaining has utility zero. Utility assumes a correct answer earns one and a wrong answer costs the selected penalty.

Synthetic intervals use the registered two-stage bootstrap: resample templates, then questions within each chosen template. Whole-template-only intervals and leave-one-template-out extrema are also saved. Only ten templates exist. Percentile intervals at zero or one are boundary-limited and do not demonstrate zero population risk. The retrospective scoring/interval repair is not a new preregistered confirmation.

## Reproduce

Use Python 3.12.15 with torch 2.14.1+cpu, transformers 5.20.2, numpy and matplotlib; exact installed package versions are recorded in `environment.json`. Model and tokenizer use the immutable revision in `model_revision.txt`. CPU bf16, two threads, greedy decoding, thinking disabled, batch one, max 64 new tokens. Run commands from the repository root with the memory-limited CPU wrapper documented in PLAN.md:

```sh
python selective-abstention/run.py --part real --pilot
python selective-abstention/run.py --part fake --pilot
python selective-abstention/run.py --part real
python selective-abstention/run.py --part fake
python selective-abstention/analyze.py
python selective-abstention/validate.py
```

Generation resumes by question and condition. Pass `--output-dir /path/to/empty-directory` to both generation commands for an independent replication; never overwrite preserved raw outputs. `compute.jsonl` records elapsed time, maximum resident memory and package versions per invocation. Pilot generations remain in the full fixed sample. Analysis reads the older outputs without changing them.

## Corrections to earlier reporting

The larger-model test produced 100 → 1 substantive answers on synthetic questions after review, not 100 → 8 fabrications. Its unchanged automatic labels are also reported. Real abstentions are 45 rather than 46 after fixing the “fictional character” false positive. The earlier GPU was an NVIDIA L4, not a T4. The cause of malformed refusal spelling is unknown; attributing it to CPU bf16 without a controlled comparison is speculation. Old summaries are preserved as historical artifacts; use `completed/summary.json` here for corrected interpretation.

## Completion artifacts

Final analysis and publication table data are in `completed/`; the root summary and labels are preserved incomplete snapshots. An interrupted synthetic invocation saved ten additional outputs without final invocation metadata. `interrupted-compute.json` records their measured per-answer time; its peak RSS is unknown. Generation resumes from checkpoints without repeating those answers. Full-invocation records remain in `compute.jsonl`.

The preserved `questions.json` includes legacy administrative provenance. `public_questions.json` changes only that metadata; question text, answers, aliases and identifiers are identical. Use the public export script for a publication copy; it sanitises provenance without changing the preserved research inputs.
