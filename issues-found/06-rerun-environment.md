# The follow-up re-test ran in a different environment from the original run

The original run used a Colab L4 with transformers 4.57.1. The re-test ran on a local CPU in bf16 with transformers 5.20.2 (same pinned model revision, prompts, greedy decoding and 64-token cap). The first launch crashed on `config._commit_hash`, which 5.x removed, so the metadata now falls back to the pinned revision string. Greedy outputs can differ slightly across hardware and numerics, so original vs re-test is a cross-setup comparison, not an identical replication.
