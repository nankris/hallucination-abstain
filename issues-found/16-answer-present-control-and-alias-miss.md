# Answer availability does not reliably overcome the existence instruction

The previous explicit-existence test had no positive control showing whether the model could answer when the information was supplied. Interpreting all refusals as a lack of knowledge or an unconditional prompt effect would exceed the evidence.

The frozen answer-present control uses all 70 real questions, with four exact comparator replays. It returns 16 correct extractions, one alias miss and 53 refusals. Correct-rate gain is 22.9 percentage points [95% CI 12.9, 32.9], but the predeclared 80% extraction target fails. Supplying the answer changes behaviour without restoring reliable extraction. The article now states this and avoids an internal-mechanism explanation.

The alias miss is “Heralry” for “Heraldry”. This is a spelling error rather than demonstrated factual invention. The saved primary label is unchanged, while the figure calls it an alias miss. Accepting it yields 17/70 (24.3%), which still fails the fixed target. Every new response was inspected; this is extraction review rather than an external factual audit.

Evidence: `../answer-present-control/raw_generations.jsonl`, `summary.json`, `reviewed_labels.csv`, `README.md`, and the dated frozen section in `../PLAN.md`. Status: addressed by a transparent diagnostic; broader held-out generalisation remains untested.
