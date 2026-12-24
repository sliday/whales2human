# Plan: do two companions change their movement in the same hour?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** On the same tracks we have just scored two forecasts of a whale's next hour, planned in `research/companion-course` and `research/towards-companion`. Neither the companion's last course nor the way to it helped. Yet some pairs stay within 2 km for 60 hours. One reading is that they change course together, within the hour, so that a cue from the hour before comes too late. This plan tests that reading. The question was chosen after seeing those two results.

**Data.** GPS fixes of 26 whales by Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. No sound. Hash in `tracks.py`.

**Score.** Positions on whole hours, straight between fixes at most 1.5 hours apart. From each velocity of an hour we take away what the whale's own last one and three hours foretell (two weights, fitted on all whales without looking at pairs). The rest is the news of that hour. For all pairs within 5 km at the start of the hour, the agreement of their news is a correlation of vectors, from -1 to 1.

**Chance.** The news of one whale is turned by a random angle, one for each block of six hours and shared by all pairs in it, 9,999 times.

**Rule.** One-sided p ≤ .05: "they change together". Otherwise "not shown".

**Power** (`shared_turn.py --plan`). If 20% of the news is shared, it is found in about 70% of tries, 30% in nearly all, 10% in about 20%. False alarms 3 to 5%.

**Also planned** (`--extra`), deciding nothing. The same by distance, 0–1 to 80–300 km. A link that stays at 20 km and more would point to wind, current or tide, or to the tags, not to company. Without each encounter, each alone, without the largest pair. One whale's news against the other's 1, 2, 3 and 6 hours later. Other satellites and gaps, steps of two hours. Control: the companion 24 to 72 hours later. A second program.

**What a yes would not show.** Who began, by which sense, or that sound carried it. Both could answer the same food or slope.

**Seen before writing this.** Distances, speeds, numbers of pair-hours, and both forecasts above with their checks. Not whether two whales agree in the same hour.
