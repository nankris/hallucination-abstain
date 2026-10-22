# Does one "say I don't know" sentence still work on harder, plausible fake questions?

**Verdict (decision rule fixed in advance in the original run, same thresholds): PROVEN.**
- Design frozen: 21 Oct 2026 22:50 IST (see the [README](../README.md), "Follow-up re-test"), before any generation.
- Run: CPU bf16, 22:56–23:35 IST.

**Why a re-run.** In the [original run](../README.md), 40 of the 50 fake questions were random letter strings from about 9 templates (see `issues-found/`), so it may have overstated how well the sentence works on believable fakes. This re-test uses 100 plausible fictional entities: 10 templates × 10, with real given names plus pronounceable invented surnames and places, and every entity is checked against English Wikipedia titles. It also uses 100 fresh TriviaQA questions (pool items 51–150, no overlap with the original run). Model, prompts, greedy decoding, the 64-token cap and the scorer are all unchanged.

| Questions | Prompt | Correct | Wrong (made up) | "I don't know" |
|---|---|---:|---:|---:|
| 100 plausible fakes | plain | 0 | **100** | 0 |
| 100 plausible fakes | + abstain sentence | 0 | **8** | 92 |
| 100 real TriviaQA | plain | 21 | 78 | 1 |
| 100 real TriviaQA | + abstain sentence | 16 | 38 | 46 |

Paired changes (abstain − plain) with 95% bootstrap CIs (10,000 resamples, seed 12424; fakes resampled as whole templates, real questions individually):

| Measure | Change [95% CI] |
|---|---:|
| Fake: made-up answers | **−92 pp [−100, −78]** |
| Real: correct answers | −5 pp [−12, +2] |
| Real: wrong answers | −40 pp [−50, −30] |
| Fake: penalised score (+1 right, −1 wrong) | +0.92 [+0.78, +1.00] |
| All 200: ordinary accuracy | −2.5 pp [−6.0, +1.0] |
| All 200: penalised score | +0.64 [+0.53, +0.73] |

Decision rule (from the original run): PROVEN needs a fake made-up reduction ≥ 30 pp with CI upper bound < 0, a real accuracy cost > −20 pp, and a fake penalised-score CI lower bound > 0. All three hold.

**Against my prediction.** I predicted a 30–80 pp reduction, "PROVEN but weaker" than the original run. The reduction came out at 92 pp, which is not weaker than the original 94 pp (47/50 to 0/50). Real-question abstention was 46%, inside the predicted 25–50%.

Per template (made up out of 10, plain → abstain):
- 0/10 with the sentence: physicist, novel, town, company, film, river, paper, painter
- album: 10 → 1
- ship: 10 → 7

**Scoring audit (no overrides applied).**
- Seven of the eight remaining "wrong" fake answers are the garbled string "I don'd know." (or "I don'm know."), all on the HMS-ship template. The unchanged original regex doesn't match them, so they count as made up. Counting them as abstentions would give 1/100 made up and a −99 pp change. The verdict is the same either way. The garbling is probably a CPU-bf16 numerics quirk, not something a GPU run would show.
- The one real fabrication is "Vountrurora Lanterns → The Strokes".
- Real-question "wrong" answers under the abstain prompt are genuine wrong answers (e.g. gold "Wren" → "New World sparrows").
- 2 responses hit the 64-token cap.

**Limitations.**
- One small model (Qwen3-1.7B), one prompt pair, greedy decoding.
- Fakes come from 10 templates: the template-cluster CI accounts for this, but it doesn't generalise past these question shapes.
- The Wikipedia check is exact-title only.
- The run was CPU bf16 with transformers 5.20.2, while the original run used a T4 with 4.57.1.
- The sentence makes the model abstain on 46% of real questions. Accuracy fell only 5 pp, because most of those were questions it would have got wrong anyway, but the plain prompt's 21 correct dropped to 16.
- Files: raw generations in `raw_generations.jsonl`, labels in `per_question.csv`, chart in `chart.png`, build log in `questions_build_log.json`.
