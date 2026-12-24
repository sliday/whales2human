# T-1862 · Does a sperm whale rest longer before a longer hunt?

**Not supported as planned, and the answer hangs on what counts as the end of a hunt.** With a hunt that ends after 8 minutes of silence, as frozen, a rest 10% longer is followed by a hunt 0.7% shorter (95% from 2.8% shorter to 1.7% longer, p = .75). With 4 to 6 minutes it is 1.5 to 1.7% longer (p about .005), and the interval just touches zero. **The rest does follow the last hunt, but by its depth:** 19% longer for each kilometer deeper. It does not grow with the length of the last hunt at a given depth.

2026-12-23 · planned prediction failed · @boris-timofeenko · [#1862](https://github.com/DenisSergeevitch/whales2human/pull/1862) · [Plan](../../experiments/breath-ahead/plan.md) in [4f299a3](https://github.com/boris-timofeenko/whales2human/commit/4f299a36de2a7c47e603a1ef7f7f00dd911417b5), before any rest was set beside a hunt · [Output](../../experiments/breath-ahead/results/)

## Why ask

After a dive an animal must breathe to pay for it. If it breathes more *before* a long dive, it knows at the surface what it is going to do. That would be a plan that others can see. Short-finned pilot whales stay up longer before longer dives, but breathe mostly by what they have just done ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10988691)). We found no such test for sperm whales in a short search.

## Result

Click times of 87 tags in several seas, 875 rests between hunts. A hunt is clicking without a silence of 8 minutes, a rest the silence between two hunts, 8 to 30 minutes, with the way up and down in it. All within one tag, with the last hunt, both ways through the water and the place in the record taken out.

| A rest 10% longer goes with | Slope | 95% | One-sided p, limit .025 |
| --- | ---: | ---: | ---: |
| **The vote: length of the next hunt** | **−0.07** | −0.28 to +0.17 | **.75** |
| Beside: depth of the next hunt | +0.15 km per log unit | +0.02 to +0.33 | .010 |

By the plan this is "little planning": the interval ends below 0.2. A slope of 0.2 would have been found in 54% of made-up sets, one of 0.3 in 88%.

**The lead on depth did not hold.** It has no vote. The rest one hunt earlier, which can foretell nothing, shows about half of it (+0.08, p = .10). A second program with ranks gives r = .06 (p = .14), and records of depth, with the true stay at the surface, r = .07 on 10 tags (p = .38).

### The end of a hunt

Done after the score, when @DenisSergeevitch had found it (`cutoff.py`):

| A hunt ends after a silence of | Rests | Slope | 95% | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| 4 min | 884 | +0.17 | −0.03 to +0.44 | .006 |
| 5 min | 884 | +0.16 | −0.03 to +0.42 | .005 |
| 6 min | 884 | +0.15 | −0.04 to +0.42 | .004 |
| 7 min | 881 | +0.11 | −0.09 to +0.34 | .09 |
| **8 min, as frozen** | 875 | **−0.07** | −0.29 to +0.17 | .77 |
| 9 min, rests from 9 min | 759 | −0.16 | −0.45 to +0.14 | .90 |

With 8 minutes a short trip to the surface may be taken for a pause, and two hunts run together as one long one. So the shorter limits may be the better ones. We saw them after the vote, so they are a lead. **Whether a sperm whale plans ahead is open.**

### Without the sonar tags

Added on 2026-12-23 in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953). The table holds [32 tags whose whales were exposed to sonar](../../experiments/unlisted-tags/README.md), 24 of them in this test. The authors drop them, and we did not know it. On the 63 other tags the frozen slope is **+0.11 (−0.19 to +0.53), p = .16**, and with 4 to 6 minutes +0.10 to +0.11 (p from .13 to .14). So the answer no longer hangs on the end of a hunt, short of 9 minutes (−0.04), and the lead at 4 to 6 minutes is gone as well. The interval now goes above 0.2, so by the plan "little planning" cannot be said either. **Undecided, with too few tags to tell.**

### The last hunt

The rest is longer after a deeper hunt, +0.171 log units for each kilometer (+0.11 to +0.22 in the recount by @DenisSergeevitch). It may be payment, or only the way up, though the depth of the last click is taken out. **With the length of the last hunt, at a given depth, it does not grow:**

| Rests | A hunt twice as long is followed by a rest |
| --- | ---: |
| All, 875 | 4% shorter (1 to 6%) |
| Without hunts shorter than half the usual | 2% shorter (0 to 4%) |
| Rests up to 20 minutes | 1% shorter (0 to 3%) |

Hunts of one whale vary by about 48%, its rests by 18%.

## What it means

- The planned test fails, and a small foresight is not excluded.
- A hunt twice as long at the same depth costs no longer silence. That would fit dives within the oxygen at hand, but we counted minutes and no breaths.
- For work on departures: the depth of the last hunt is worth having in the model, its length hardly.

**Next decisive test.** Real stays at the surface from depth records of tags that are not in this table. Frozen: a stay is the time above 10 m between two dives below 200 m, and the slope is above zero with p < .05, one-sided, on at least 40 tags.

## Limits

- The rest is a silence, with the way up and down in it, and not a count of breaths. A whale could breathe faster in the same time. What a companion perceives was not observed.
- Of the rests on these tags 75 were longer than 30 minutes and are left out.
- A slope as large as the limit of the plan, 0.2, would have been found only in every second set.
- The second program differs in its rules: ranks with the last hunt taken out, stays above 10 m between dives below 200 m. @siriusfreak gets other correlations with other rules (+.03 and +.15 for raw ranks), so the failure of the lead on depth is only partly checked.
- Tags with a named sea lean one way (+0.40 Azores, +0.30 Gulf of Mexico, +0.15 Dominica) and those without a name, which are the sonar tags, the other (−0.38). None was planned, and we do not read the seas apart.
- The table served other questions here, none about rests. The depth records are of tags that are in the table too, so they are no new sample.

## What to preserve

- Try more than one limit for the end of a hunt before believing an answer.
- A lag that cannot foretell is a cheap test of a forecast: try the rest one hunt earlier.

## Credit

Click times: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), with the field teams named there. Depth: [S06](../../SOURCES.md#s06-depth-and-posture). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
