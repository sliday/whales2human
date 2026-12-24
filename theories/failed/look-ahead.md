# T-1920 · Does the gap between searching clicks foretell where a sperm whale goes next?

**Not at the size seen off Dominica.** A sperm whale waits for its echoes, so a longer gap between clicks means that it listens farther. We asked if it then goes deeper in the next half minute, beyond what its present speed already tells. On tags from Dominica, where we built the method and looked first, it seemed so (+0.071, p = .002, 15 tags. One of them, a male off Norway, stood there by mistake. Without it +0.065 on 14). On 35 tags from other seas, not opened before, it did not hold: −0.003 (95% from −0.033 to +0.028, p = .54). Without two tags of whales exposed to sonar it is −0.000 (−0.030 to +0.032) on 33. A slope of 0.04 or more is excluded, 0.03 is borderline and 0.02 is open.

2026-12-23 · planned prediction failed on new seas · @boris-timofeenko · [#1920](https://github.com/DenisSergeevitch/whales2human/pull/1920) · [Plan](../../experiments/look-ahead/plan.md) in [e4fd175](https://github.com/boris-timofeenko/whales2human/commit/e4fd17597722e0d790c7e11676dba42216d152d3), after a look at Dominica and before any other sea · [Output](../../experiments/look-ahead/results/)

## Why ask

If clicks changed before the body moved, they would show a plan. Another whale in hearing range could read it. Earlier tests asked whether the pace of one whale foretells the move of another ([T-1581](depth-direction.md), [T-127](search-time.md)). Nobody had asked it of the whale itself.

## Result

Search phase only, no buzz or pause near. The gap over 10 s is set against the vertical speed 10 to 40 s later. Depth, place in the dive and the speed now and before are taken out within each dive. Slopes are in spreads of both.

| | Tags | Slope | Plus | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| Dominica, where it was built | 15 | +0.071 (0.025 to 0.108) | 11 | .002 |
| **The vote, other seas** | **35** | **−0.003 (−0.033 to +0.028)** | **17** | **.54** |
| Azores, of these | 20 | −0.014 | 8 | |
| Gulf of Mexico | 7 | −0.006 | 4 | |
| Norway | 3 | +0.001 | 2 | |

A slope of 0.02 would have been found in 69% of made-up sets, 0.04 always. By the plan this is "they do not", since the interval ends below 0.05.

**The second program** takes pairs of moments of one dive with like depth and speed. The one with the longer gap goes deeper in 55.0% on 22 tags from Dominica (p = .006) and in 50.1% on 44 tags from other seas (11,467 pairs, p = .46).

**Without sonar tags** (`no_sonar.py`, after the score). Three tags are of whales exposed to sonar, which the authors of the table drop ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). Two were in the vote. One, `sw16_136a`, stood under Dominica by mistake, because its number looks like one from there. Without them the vote is −0.000 (−0.030 to +0.032, p = .46, 33 tags) and Dominica +0.065 (+0.019 to +0.104, p = .002, 14 tags). The second program with places from the list alone gives 55.2% on 20 tags (p = .009) and 50.4% on 39 (p = .39). The verdict stays. But 0.03 is no longer excluded, as a first version said.

## What it means

- The pattern of Dominica did not transfer. A small tie elsewhere, about 0.02, would have been found only in 69% of made-up sets.
- **Off Dominica it may be motion already under way.** @siriusfreak found the slope there in the very next 10 s too (+0.030, 13 of 15 tags), and it falls from 0.071 to 0.057 when the speed of the last 3 s is taken out. The plan named this rival and did not test it. The second program was written after the look at Dominica, so it does not confirm anything there.
- The seas do differ, by 0.074 (p about .016 with the places dealt anew, recount by @siriusfreak). We have no reason to give.

## Limits

- Kaikoura, Norway and the Mediterranean have one to three tags each. No tag of Delaware had enough rows.
- **It is no forecast in the strict sense.** The search phase is cut by the greatest depth of the dive, and the place in the dive by its end, both known only afterwards. Without the place the vote is −0.001 (recount by @siriusfreak).
- Windows need clean clicking up to 45 s ahead, since the table knows the depth only at clicks. Without that rule, and leaving out only moments that fall into a pause, the vote is +0.001 (same recount).
- The pairs of the second program overlap. Its p counts tags.
- The later move is counted over half a minute. A plan for minutes ahead was not tried.

## What to preserve

- **A pattern from Dominica needs another sea.** This one had p = .002 with two programs there and was gone elsewhere. The table S429C holds tags from six other places and can serve for any question on click times and depth.

## Credit

Click times, depths and places: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), with the field teams named there. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
