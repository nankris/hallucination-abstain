# Refusal regex also swallows substantive character answers

**What:** The scorer treats the word “fictional” anywhere in a reply as abstention. The real trivia question about books featuring a fictional character received “Benny” and “Bobby”, both wrong names, but both replies were labelled abstentions.

**Evidence:** The two real-character rows and seven malformed refusal rows are preserved with before/after labels and explanations in `selective-abstention/completed/reviewed_labels.csv`; `summary.json` lists all nine corrections. All 400 saved responses were inspected for refusal-versus-answer classification. Real factual correctness otherwise retains the gold-alias scorer.

**Impact:** Corrected real counts are 21 correct / 79 wrong / 0 abstain for plain, and 16 / 39 / 45 for instructed. Corrected fake counts are 100 wrong versus 1 wrong. The older automated counts must not be presented as counts of substantive fabrications.

**Fix/status:** Separate reviewed labels, original labels unchanged. A broad refusal regex is not a safe general-purpose answer judge. New responses are inspected for substantive text surrounding refusal terms. No claim of exhaustive external factual verification.
