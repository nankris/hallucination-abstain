# Bootstrap implementation and missing decision baselines

**What:** The earlier protocol promised template resampling followed by within-template resampling, but the code only resampled whole templates. Its permissive accuracy-loss gate did not measure selectivity. Fake penalised-score gain duplicates the wrong-rate reduction mathematically.

**Evidence:** `scripts/analyze_believable_fakes.py` versus the design in README. `selective-abstention/completed/summary.json` saves both interval implementations, leave-one-template-out sensitivity, transitions, binary AUROC, and utility across error penalties and real/fake mixtures.

**Impact:** The unchanged automatic fake-rate change has two-stage CI −100 to −76 points rather than whole-template −100 to −78. The corrected change is −99 points with two-stage CI −100 to −96. Large suppression survives; population-wide reliability does not follow. Always abstaining can beat the instruction when errors cost enough.

**Fix/status:** Reanalysis implemented without changing historical results. All reanalysis is retrospective. New real-question experiment uses a frozen selectivity criterion and a confidence-ranking baseline. Ten templates and the small fresh real sample limit inference.
