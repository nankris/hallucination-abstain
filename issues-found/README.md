# Issues found: 124 hallucination-abstain

Read-only review by Grok Bot, 21 Oct 2026 22:45 IST. No results were changed.

| # | Issue | Severity | Status |
|---|---|---|---|
| 01 | [Most fake entities are random letter strings (40/50), so the fake set is easy to spot](01-fake-entities-are-random-letter-strings.md) | **High (interpretation)** | **Addressed by 124b** (21 Oct 23:40 IST): with 100 plausible, Wikipedia-checked fakes, made-up answers still fell 100% → 8% (−92 pp [−100, −78]). v1's headline holds for believable names in this setup. See `v2/RESULTS.md` |
| 02 | [Bootstrap ignores template clustering (~9 templates)](02-template-clustering-and-ci.md) | Medium | **Addressed in 124b** (template-cluster bootstrap, 10 templates × 10) |
| 03 | [Low real-question baseline (28%) and 40% abstention on answerable questions](03-real-accuracy-floor-and-over-abstention.md) | Medium | Documented |
| 04 | [One model and prompt pair; stale reproduction paths](04-single-model-prompt-and-environment.md) | Low | Documented |
| 05 | [Scorer misses the garbled abstention "I don'd know." (124b)](05-garbled-abstention-scored-wrong.md) | Low (conservative) | Documented. No override; counting them as abstentions moves −92 to −99 pp |
| 06 | [124b ran on CPU bf16 with transformers 5.20.2 (v1: T4, 4.57.1)](06-124b-environment.md) | Low | Documented |
