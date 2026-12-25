# Near-total abstention and answer rewriting limit selective-answering claims

**What:** Both smaller-model prompt pairs decline 67 of 70 real questions. The instruction retains only two correct answers and one error, tying mean-token-log-probability rejection at the same answer count. Under the paraphrase, one of the three retained questions changes from a correct plain response to an incorrect instructed response.

**Evidence:** `selective-abstention/raw_generations.jsonl` and `completed/summary.json`, keys `fresh_real`, `transitions`, `confidence_rejection`, and `plain_answers_retained_by_instruction`.

**Impact:** Accuracy among answered questions hides a large loss of useful answers. Binary abstention AUROC measures rejection of plain-answer errors, not final response correctness. A matched-coverage point tie is not evidence of equivalence. Two wordings share the same items and cannot be pooled as independent samples.

**Fix/status:** Report total correct, wrong and abstained counts, the primary original-wording result, separate paraphrase sensitivity, paired uncertainty, and the answer-rewriting distinction. Both selectivity tests are inconclusive under the frozen rule. No deployment-calibration or general model-size claim is made.
