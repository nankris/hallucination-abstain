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

## Follow-up corrections

- [Refusal substring false positives and reviewed labels](07-refusal-substring-and-reviewed-labels.md): nine historical label corrections; originals preserved.
- [Bootstrap protocol and utility baselines](08-bootstrap-protocol-and-utility-baselines.md): two-stage uncertainty and selective answering replace the broad “proven” interpretation.
- [Hardware provenance and bounded replication](09-hardware-provenance-and-feasibility.md): L4 correction, untested spelling-cause claim, and memory/sample limits.

The historical entries above describe the automatic analysis. Their 8/100 fake errors and 46/100 real abstentions are superseded for interpretation by reviewed counts of 1/100 and 45/100. T4 references above should read L4. Whole-template bootstrap is not the originally specified two-stage bootstrap.
- [Interrupted ablation and incomplete artifacts](10-interrupted-ablation-and-incomplete-artifacts.md): resumed saved checkpoints; completed analysis is separate from earlier snapshots.
- [Over-abstention and answer rewriting](11-over-abstention-and-rewriting.md): only three real answers survive either wording; matched-confidence baseline ties final counts.
- [Public question provenance](12-public-question-provenance.md): descriptive metadata in a separate publication copy; research inputs preserved.
- [Real-clause cost and validator syntax](13-real-clause-cost-and-validator.md): paired real-question extension and repaired executable validation.
- [Alias match versus statement correctness](14-alias-match-is-not-statement-correctness.md): two explicit statement-level defects, preserved primary scoring and separate sensitivity.
- [Explicit existence wording still declines everything](15-explicit-existence-still-declines-everything.md): paired wording test fails to restore real answers; degenerate intervals and a guarded incomplete-analysis attempt documented.
- [Answer-present control and alias miss](16-answer-present-control-and-alias-miss.md): supplied answers restore only limited extraction; spelling failure separated from factual invention.
- [Number audit and claim scope](17-number-audit-and-claim-scope.md): 333 occurrence checks, zero numerical mismatches, signed-change clarification and narrower interpretation.
