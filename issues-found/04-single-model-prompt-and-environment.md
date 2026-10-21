# 04: One model, one prompt pair, greedy, and stale reproduction paths

- One model (Qwen3-1.7B, thinking off), one plain/abstain prompt pair, greedy decoding, and 64 max new tokens (2 plain fake answers hit the cap).
- The ≥30-point threshold is judged on the point estimate. The CI only establishes direction (stated in the README).
- The "Reproduce" section references `/workspace/tools/setup.sh` and `mlenv`, which don't exist on the current box. Use any Python env with the pinned `requirements`. The scripts themselves run unchanged.
- **Status:** Documented.
