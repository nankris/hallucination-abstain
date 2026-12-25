# Hardware provenance and bounded replication

**What:** Historical prose describes the original GPU as T4 although `results/metadata.json` and `results/compute.json` record L4. Claims that CPU bf16 caused malformed refusals have no controlled evidence.

**Impact:** Original GPU versus later CPU results cannot isolate item construction from environment effects. The new CPU replication uses Qwen3-0.6B: bf16 1.7B weights alone need roughly 3.4 GB, beyond the current working-memory allowance. Only 70 untouched questions remain in the saved real pool.

**Fix/status:** Corrected the active README and interpretation; preserved old result artifacts with an explicit erratum in `selective-abstention/README.md`. Fresh selectivity is a small-model, small-sample replication, not the larger multi-model study. Its power limits are frozen in PLAN.md. No unsupported hardware-cause claim remains in the new article.
