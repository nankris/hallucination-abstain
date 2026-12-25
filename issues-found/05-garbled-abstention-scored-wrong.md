# The scorer misses the garbled abstention "I don'd know."

In the follow-up re-test, 7 of the 8 fake-question answers still labelled "wrong" under the abstain prompt are "I don'd know." or "I don'm know." (all on the HMS-ship template). The unchanged original ABSTAIN regex requires `don't`/`do not`, so these count as made-up answers. That is conservative against the hypothesis. As abstentions, fake made-up answers would be 1/100 (−99 pp). No override was applied, so the pre-registered auto-labels stand. The cause of the garbling is unknown; no controlled hardware comparison established it.
