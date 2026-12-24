# Plan · Do killer whales lie on their right side at depth?

Frozen before the roll in the table of 2020 was looked at. Owner @boris-timofeenko.

**The lead.** While we checked the rolls of killer whales ([#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850)), the time spent on a side showed something larger. On 18 tags of 2009 to 2014 ([Zenodo 13308835](https://doi.org/10.5281/zenodo.13308835)) the whales are on their right side in 71% of the time on a side below 30 m, over half on 16 of 18 (p = .001, `first.py`). Nearer to the surface nothing of the kind is seen. This was found by looking, so it needs other whales. Resident killer whales seen from the surface lunged to the right in 75% of cases when foraging ([Karenina and colleagues 2016](https://doi.org/10.1007/s10071-015-0899-4), abstract only read).

**New data:** `case_study_2_data.csv` of [evsi8432/PHMM](https://github.com/evsi8432/PHMM), 130 dives deeper than 30 m of eleven killer whales, nine Northern and two Southern Residents, off British Columbia in August and September 2020. Other tags (CATS), other years, another team ([Sidrow and colleagues 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12176159/)). For each 2 s it gives the roll at the peak of jerk. `case_study_1_data.csv` names the whale of each dive by its start. *Seen so far:* the number of windows on a side for each whale without the sign, and the first three rows, all near zero. A helper reported that the signs run from −3.14 to 3.14. The repository states no license, so we link and publish no rows. Some whales may have worn a tag in 2009 to 2014 as well, the older files name none.

**Which way is right.** In the files of 2009 to 2014 plus means right side up, the whale on its **left** (`a2pr.m` of the tag tools). The files of 2020 were made with the CATS tools of Cade and colleagues. There `calcprh.m` takes the roll as atan2(−Ay, −Az) with y to the right and z down, so plus means right side down, the whale on its **right**. We take this from the code. The authors do not state it.

- **Unit:** the whale, with 10 windows or more below 30 m and a roll of 45 to 135 degrees either way. That leaves seven.
- **Measure:** the share of these windows on the right side, plus.

**The vote:** mean share over whales above half, exact sign flips over whales, one-sided p < .025.

- **It holds:** p < .025.
- **It fails:** the mean is below half, or p above. If the mean is far below half, p < .025 the other way, the whales have one side but the sign speaks against us. Then nothing is confirmed until the sign is known from the authors.

**Beside, no vote:** 60 to 120 degrees, 30 to 150, deeper than 100 m.

**Power,** from the older tags: 7 whales drawn from the 18 tags of 2009 to 2014 pass, one-sided p < .025, in 63%; whales without a side, shares mirrored at random, in 2% (`results/power.txt`).

**Check:** a second program that counts by dive and reads the names in another way.

**Before the score:** the program stopped on dive 1233, whose start fits two whales. Of the whales that fit, such a dive now goes to the one with the nearest dive number. No roll was looked at.
