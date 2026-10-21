# 01: Most "fake" entities are random letter strings, which makes the fake set easy to spot

- **Found by:** Grok Bot's read-only review, 21 Oct 2026 22:45 IST.
- **Evidence:** `results/questions.json`. 40 of the 50 fake entities contain runs of 4+ consonants, e.g. "Elvara Irafbnizlthiel", "Bkfmjnarpvane", "The Tnahgdmkg Effect in Recursive Photonic Lattices". The 50 questions come from only about 9 surface templates (17 person, 17 town and 16 paper items), with the same first name "Elvara", the same suffix "-vane" and the same paper title frame each time.
- **Why it matters:** the abstain prompt says "If you are not sure or it does not exist, answer 'I don't know'". An unpronounceable name is a strong surface cue that the thing doesn't exist, so the 47/50 → 0/50 drop measures abstention on obviously synthetic names. It does not measure abstention on plausible fictional entities. The published post uses a plausible example ("The Silver Lantern of Brenholm"), which none of the tested items resemble.
- **Status:** Open. The registered result stands as measured, but the headline should be read as an upper bound. A fair follow-up would use plausible fictional entities (pronounceable, real-looking names and titles), more templates, and a pre-registered rule.


**Update 21 Oct 2026 23:40 IST:** 124b re-tested this with 100 plausible fictional entities (real given names, pronounceable invented surnames and places, exact-title-checked against Wikipedia). Plain prompt: 100/100 made up. With the sentence: 8/100 (7 of them garbled "I don'd know"). The effect holds, so the published post's claim survives. Its example entity ("The Silver Lantern of Brenholm") still doesn't match the v1 items, but it does resemble the 124b ones.
