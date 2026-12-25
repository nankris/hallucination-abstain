# Interrupted ablation and incomplete reporting artifacts

**What:** Synthetic generation stopped after 26 of 400 outputs. The root follow-up summary contained only 16 fresh responses, while the draft retained two unreplaced result placeholders. The complete real-question run had already saved 280 responses.

**Evidence:** `selective-abstention/full-fake.log`, checkpointed `raw_generations.jsonl`, and the preserved root `summary.json`. Ten synthetic checkpoints have no completed invocation record in `compute.jsonl`.

**Impact:** The incomplete summary cannot support claims about the finished study. Peak memory and total invocation time cannot be reconstructed for the interrupted invocation.

**Fix/status:** Resume missing question/condition pairs without regenerating completed answers. Save final analysis separately in `selective-abstention/completed/`; retain earlier raw outputs, logs and incomplete summaries. `interrupted-compute.json` records the ten outputs' measured generation time and explicitly leaves peak memory unknown. The final validator checks all 680 outputs, historical file hashes, sample disjointness and paired coverage.
