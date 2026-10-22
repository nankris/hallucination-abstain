# Issues found: hallucination-abstain

Independent read-only review, 21 Oct 2026 22:45 IST. No results were changed.

| # | Issue | Severity | Status |
|---|---|---|---|
| 01 | [Most fake entities are random letter strings (40/50), so the fake set is easy to spot](01-fake-entities-are-random-letter-strings.md) | **High (interpretation)** | **Addressed by the follow-up re-test** (21 Oct 23:40 IST): with 100 plausible, Wikipedia-checked fakes, made-up answers still fell 100% → 8% (−92 pp [−100, −78]). the original headline holds for believable names in this setup. See [`believable-fakes-rerun/RESULTS.md`](../believable-fakes-rerun/RESULTS.md) |
| 02 | [Bootstrap ignores template clustering (~9 templates)](02-template-clustering-and-ci.md) | Medium | **Addressed in the follow-up re-test** (template-cluster bootstrap, 10 templates × 10) |
| 03 | [Low real-question baseline (28%) and 40% abstention on answerable questions](03-real-accuracy-floor-and-over-abstention.md) | Medium | Documented |
| 04 | [One model and prompt pair; stale reproduction paths](04-single-model-prompt-and-environment.md) | Low | Documented |
| 05 | [Scorer misses the garbled abstention "I don'd know." (follow-up re-test)](05-garbled-abstention-scored-wrong.md) | Low (conservative) | Documented. No override; counting them as abstentions moves −92 to −99 pp |
| 06 | [The follow-up re-test ran on CPU bf16 with transformers 5.20.2 (original: T4, 4.57.1)](06-rerun-environment.md) | Low | Documented |
