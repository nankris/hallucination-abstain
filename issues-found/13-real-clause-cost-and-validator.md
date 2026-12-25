# Synthetic clause equivalence leaves real-answer cost untested

**What:** The completed clause ablation tested only synthetic questions. Equal refusal there cannot establish equal utility or selectivity on real questions. Separately, the follow-up validator had an unexpected leading space before its top-level question lookup, causing an IndentationError.

**Evidence:** `selective-abstention/completed/summary.json`, key `ablation`; the original real arms contain only plain and combined instructions. The new paired extension is in `real-clause-ablation/`. The validator failed Python syntax inspection at its lookup assignment.

**Impact:** The earlier article could describe suppression but could not compare the real-answer cost of the individual clauses. A validation claim was not reproducible from the saved script as written.

**Fix/status:** Added a frozen exploratory real-question clause comparison, preserving all earlier outputs. Removed the validator's single erroneous leading space and executed it successfully. New comparison results and uncertainty are saved separately; interpretation must respect the frozen correct-answer and added-error requirements.
