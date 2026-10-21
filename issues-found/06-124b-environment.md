# 124b ran in a different environment from v1

v1 ran on a Colab T4 with transformers 4.57.1. 124b ran on the shared box CPU in bf16 with transformers 5.20.2 (same pinned model revision, prompts, greedy decoding and 64-token cap). The first launch crashed on `config._commit_hash`, which 5.x removed, so the metadata now falls back to the pinned revision string. Greedy outputs can differ slightly across hardware and numerics, so v1 vs 124b is a cross-setup comparison, not an identical replication.
