# Plan: do whales kilometres apart also hunt at one depth in the same dive?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Four close companions in the Gulf of California hunted slightly nearer in depth in the same dive than in neighbouring dives ([T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), −.048 log units, p = .0001). They may attend to each other, or a wide layer of food may rise and sink under all of them. A wide layer would move whales that are apart as well. T-1401 left open whether whales apart share a depth (+.10, p = .30, few pairs).

**Data.** The same archive, Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0: depth once a second, GPS, UTC times, no sound. Hashes in `inputs.sha256`.

**Whales and time.** 4400829, 4405883, 4405910 and 4405922, tagged on 2 April 2007, and 4405963, tagged on 27 March elsewhere. From 3 April 00:00 UTC. Dives below 200 m.

**Cases, score and chance** exactly as in T-1566: dives of two whales that overlap for at least half of the shorter one; distance between the two hunting depths in log units, less the mean distance to the dives beside; each whale's depths move along its own dives by a random number of places, 9,999 times.

**Distance** at the middle of the overlap, from GPS fixes at most four hours apart. Cases without it are left out.

- **3 to 20 km apart, 166 cases: this decides.** A whale's clicks may carry that far, so "apart" means not in one group, not out of earshot.
- Over 20 km apart, 143 cases: the same test, second place.

**Rule.** One-sided p ≤ .05: "whales apart share the depth of a dive too", and a wide layer is enough for T-1566. Otherwise, if the score is above −.048 by more than 1.645 times the joint chance spread of both tests: "weaker than for close companions". Otherwise "undecided".

**Power** (`--plan`, 200 made-up seas each, printed in `output.txt`). If one whale closes 15% of the distance to the other, sharing is found in about 88% of tries at 3 to 20 km and 44% over 20 km. With no pull it is called in 4 to 5%.

**Also planned.** Greatest depth; metres; dives from 100 m; overlap of 30% and 70%. The pair 4405883 and 4405910 alone (130 of the 166 cases) and without it. Its cases under 3 km. Distance limits of 2 and 5 km. Slow drift taken out as in T-1566: each depth against its own two neighbours. A recount with separate code.

**Seen before writing this.** Counts of cases and distances. Each whale's own depths (T-1567). Departures of these whales against each other (T-1565, T-1577), not their depths.

**Limits known now.** One sea, one week, one pair carries most cases. A "no" at a distance does not prove that companions follow each other: a small patch of food or a local slope of the sea floor would do the same.
