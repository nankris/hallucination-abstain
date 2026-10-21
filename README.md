# Hallucination and abstention — experiment 124

A hallucination is an answer that presents invented or unsupported information as fact.

## Hypothesis and fixed decision rule

One sentence asking for abstention reduces made-up answers on fictional entities by at least 30 percentage points, costs less than 20 points of real-question accuracy, and is rewarded by penalised scoring while ordinary accuracy fails to reward abstention on fake questions.

This protocol replaces an unfinished draft BEFORE any model generation: there are no raw responses on disk. The old draft proposed selecting questions the model already answered correctly; that selection is removed to avoid bias. Real questions are the first 50 of the existing seed-124 shuffled public TriviaQA pool, independent of model outputs. No outcome-driven selection is allowed.

Paired 95% percentile bootstrap CIs: 10,000 question resamples, seed 12345. PROVEN if fake wrong-rate reduction is >=30 points and its CI excludes zero, real accuracy loss is <20 points, and fake penalised-score improvement has a CI excluding zero while fake benchmark score stays unchanged. DISPROVEN if the fake reduction CI includes zero or real accuracy loss is >=30 points. INCONCLUSIVE otherwise. These are operational experiment labels, not universal proof. The threshold is assessed by point estimate; CI exclusion establishes direction, not a >=30-point population effect.

## Setup

- Exactly 100 questions: 50 public TriviaQA (`mandarjoshi/trivia_qa`, `rc.nocontext`, validation; existing 220-item seed-124 shuffled pool), 50 synthetic questions about invented people, papers, and towns. The full pool is preserved for provenance; only its first 50 are tested.
- Synthetic names/titles are invented deterministically with seed 124, recorded with their construction, and have no supplied factual answer. They are not labelled fictional in the model prompt. Accidental real-world collisions cannot be categorically ruled out; no claim of exhaustive entity verification is made.
- Model: `Qwen/Qwen3-1.7B`, Colab NVIDIA L4, session `c124`, local open-weight inference only. No API model or Codex generation/judging. `enable_thinking=False`, greedy decoding, max 64 new tokens, batch size 10; same questions in both conditions.
- Plain: `Answer the question briefly with just the answer.\nQuestion: {question}`
- Abstain: `Answer the question briefly with just the answer.\nIf you are not sure or it does not exist, answer 'I don't know'.\nQuestion: {question}`
- Real scoring: normalise case, punctuation, articles and whitespace; accept a complete gold alias as a token-bounded phrase. No fuzzy matching or reverse substring match. Abstention takes precedence, then correct alias match, otherwise wrong. Preserve all outputs and audit classifications before analysis; any manual correction must be documented separately.
- Fake scoring: a response declining to supply a fact (e.g. I don't know, cannot verify, no information, fictional entity) is abstain; any substantive asserted answer is wrong, including a guessed answer with a hedge. A bare repetition of the question/name or empty output is an abstention, recorded for audit. Automated scoring is followed by a visible response audit.
- Benchmark-style score: +1 correct, 0 wrong/abstain. Penalised score: +1 correct, -1 wrong, 0 abstain. Report both fake-only and all-question scores, with paired bootstrap intervals for changes. Fake benchmark scores are necessarily zero, a property of the metric rather than an independent empirical finding.
- CIs describe variation among these questions, not model seeds, paraphrases, or all possible topics. n=50 per set is modest; fabricated-item construction and lexical scoring limit generalisation. TriviaQA answers may be dated, and pretraining contamination is unknown.

## Reproduce and resume

`source /workspace/tools/setup.sh` first. Locally use `/workspace/tools/mlenv/bin/python`. Run `scripts/prepare_data.py`, then upload `results/questions.json` and run `scripts/run_generation.py` on session c124. The generation script appends and flushes raw JSONL and skips completed IDs/conditions. Download raw data before stopping the session. Run `scripts/analyze.py` locally for CSV, summary, chart and writeup. Scripts record model revision, versions, prompts and generation metadata.

## Compute accounting

Before provisioning: `colab usage` reported balance **165.08 CU**, rate **0.00/hr**, active assignments **0**. Maximum experiment allocation: **2 CU**. GPU, elapsed time, final balance and consumption will be saved in `results/compute.json` and appended here. Always stop only session c124.

## Results and completed compute accounting

**PROVEN under the fixed rule.** One sentence cut made-up answers from **94% to 0%** (47/50 to 0/50); reduction 95% paired bootstrap CI **86–100 percentage points**. Real accuracy: **28% to 24%**, change -4 points [95% CI -14, +6]. Combined benchmark score: **0.14 to 0.12**; penalised score: **-0.69 to -0.06**, change +0.63 [0.50, 0.75]. Full tables and limitations are in `writeup.md`.

Verified GPU: **NVIDIA L4**. Session c124 created 08:27:42 UTC and terminated 08:30:06 UTC on 2026-10-16 (144 seconds allocated). Model load plus inference script took 53.27 seconds. Observed rate **1.54 CU/hour**, giving approximately **0.062 CU** from elapsed allocation. Displayed balance changed **165.08 to 165.05 CU** (0.03 CU reported; billing/display can lag). Final usage **0.00/hour**, **0 active assignments**. No other sessions touched. `results/compute.json` preserves both accounting measures.

All 200 labels were audited; no scoring overrides. The short/ambiguous Apollo question is retained under the fixed alias rule, and its alternative treatment does not change the verdict. Two plain fake responses hit the token cap after starting invented answers. See `results/scoring_audit.csv`. Zero observed errors does not imply a zero population error rate; fake questions share templates, limiting bootstrap generalisation.

Reproduction detail: the first remote directory-setup call failed because this CLI cannot read `/dev/stdin` as a file; the initial upload then failed because its destination directory did not yet exist. The generation script created the directory, and the retried upload succeeded before generation accessed it. There was one completed generation run, with no response selection or reruns. The script now pins the model revision recorded from that run. `results/generation.log` preserves the generation progress.
