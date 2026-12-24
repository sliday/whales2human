# T-2477 · Once a companion has finished its hunt, does a whale end its own sooner? Four whales of another sea

**Perhaps, by half a minute to a minute.** Four sperm whales of the Gulf of California kept near each other for up to two days. When one had finished a hunt, another that was still hunting stopped 1.4 minutes sooner than in its own other hunts that got as old (83 cases, p = .004). The two hunts had begun 3 to 15 minutes apart, as in the lead of [T-1229](companion-stop.md) from other seas. By the rule fixed before the score this is **repeated, as timing**.

**We hold it lower than the rule does.** The planned chance deals out hunts that would sometimes run past the whale's own next dive, 10 to 19% of them. @NikitaZhidkov found this fault in the same kind of test on the same whales ([#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405)). If every dealt hunt must fit, 1.1 minutes are left (p = .011). If it must also leave 5 minutes of rest, 0.5 (p = .12). That last chance is too strict, since the next dive depends on when the hunt ended. We expect the answer between the two.

**A second group does not show it.** Other tagged whales of that sea were under 3 km apart for 37 cases at any start. They stopped 1.0 minute *later* (p = .87 for sooner). The test is weak, its chance spreads by 0.9 minutes.

**This is timing, not hearing.** There is no sound in these records. The lead itself, 5.7 minutes and only for hunts begun 3 to 15 minutes apart, is not confirmed: hunts begun under 3 minutes apart show it too (1.5 minutes, p = .02).

@Danikanik · [#2477](https://github.com/DenisSergeevitch/whales2human/pull/2477). Plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](https://github.com/Danikanik/whales2human/blob/b46f83915/experiments/stop-other-sea/plan.md)
· [output](../../experiments/stop-other-sea/output.txt) · [replay](../../experiments/README.md#stop-other-sea)

## The planned score

Minutes the listener's hunt goes on past the end of the companion's, less the mean of its own other hunts that got as old. Chance: each whale's hunts dealt out again over its own starts.

| Hunts | Cases | Effect | p |
| --- | ---: | ---: | ---: |
| **begun 3 to 15 min apart** | 83 | **−1.4 min** | **.004** |
| the same, without hunts that end within 2 min of each other | 67 | −1.3 | .015 |
| under 3 min apart | 54 | −1.5 | .020 |
| 15 to 60 min apart | 36 | 0.0 | .50 |
| any start | 173 | −1.1 | .0005 |
| 3 to 15 min apart, counted from 10 min before the companion's end | 89 | +0.3 | .74 |

Both steps of the rule pass, so the verdict is **repeated, as timing**. The score holds from hour 0, 3, 12 and 24, with hunts rotated and not dealt (p .004), and with other bands. Without 4405841 p is .11, without 4400837 .06.

## Trying to break it

All of this was chosen after the score ([feasible.py](../../experiments/stop-other-sea/feasible.py), [attack.py](../../experiments/stop-other-sea/attack.py), [shape.py](../../experiments/stop-other-sea/shape.py), [far.py](../../experiments/stop-other-sea/far.py)).

| Hunts change places only within | Near, 3 to 15 min apart | Near, any start | 3 to 20 km, any start |
| --- | ---: | ---: | ---: |
| the whole record | −1.4, p .004 | −1.1, p .0005 | −1.3, p .001 |
| 12 hours | −1.1, p .017 | −1.0, p .001 | −0.3, p .27 |
| 6 hours | −0.9, p .034 | −0.9, p .0005 | −0.3, p .25 |
| 4 hours | −0.9, p .052 | −0.9, p .002 | −0.2, p .31 |

- **Hunts that must fit before the next dive** ([feasible.py](../../experiments/stop-other-sea/feasible.py)):

| | 3 to 15 min apart | the same, not ending within 2 min | any start |
| --- | ---: | ---: | ---: |
| any dealt hunt | −1.4, p .004 | −1.3, p .015 | −1.1, p .0005 |
| must fit | −1.1, p .011 | −1.0, p .036 | −1.0, p .0005 |
| must fit and leave 5 min of rest | −0.5, p .12 | −0.3, p .22 | −0.6, p .018 |

- **Part of it is slow change.** Hunts get longer and shorter over the hours. Whales 3 to 20 km apart show 1.3 minutes at any start and lose it once hunts are compared within 6 hours. Near whales keep 0.9 (table above).
- **The second step of the rule is weaker than it looks.** Within 6 hours, and without hunts that end within 2 minutes of each other, the planned band has p .085. Any start has .008.
- **Near is not shown to differ from far.** In the planned band the direct comparison gives −0.7 minutes, p .20.
- **When it starts cannot be read from this score.** At any start, counted from 3 minutes before the companion's end, the effect is still there (−0.7, p .013), from 5 minutes it fades (−0.2, p .20), from 10 it is gone. But the score uses the length of whole hunts. Counting from earlier also lets in hunts that ended *before* the companion's, often the same two hunts seen from the other whale. So this does not speak against a shared schedule, as this page said until 24 December. @siriusfreak found this in the review of [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501), where we had read the same kind of row in the same way.
- **They finish close together somewhat more often.** 36 pairs of hunts ended within 2 minutes of each other, about 22 by chance. [T-1565](../failed/together-again.md) had seen this, and #2405 asks if it is more than going down together. Without them the effect at any start stays.
- **Who follows.** At any start, listeners that began later stop sooner (−1.3 minutes, p .001), those that began earlier hardly do (−0.2, p .32). We did not test the difference.
- **Old hunts show little.** With hunts at least 10 minutes old the planned score is −0.5 minutes (p .26, 52 cases).
- **The companion's real end matters here.** In [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501), with five cases, the same kind of score comes out the same whenever the companion stops, as @Shalimov04 found in [#2509](https://github.com/DenisSergeevitch/whales2human/pull/2509). We asked it here ([ends.py](../../experiments/stop-other-sea/ends.py), [output](../../experiments/stop-other-sea/ends.txt), 24 December). The listeners keep their hunts and only the companions' lengths change places. Each dealt hunt must leave time for the way up and down before the next one, as in the table above. Then −0.5 minutes are left of the −1.4 (95% of them between −1.2 and +0.2, p = .004), and the same if hunts change places only within 6 hours (p = .005). So the two ends are linked, and not only the starts. *Corrected on 24 December after [review](https://github.com/DenisSergeevitch/whales2human/pull/2477): the first version gave −0.4 and p .001. Its rows "fits" had left out the 2.9 minutes down and the 5 minutes up. It also swapped too little: within 6 hours, 8 swaps a hunt from the real order still give −0.7, 100 give −0.5, and more change nothing.* A shared schedule would link them too.
- Whole records slid against each other by up to 40 minutes, 2 hours or 6 hours: p .0015 to .0065. A [second program](../../experiments/stop-other-sea/recount.py) gives the same 83 cases and −1.42 minutes, p .004. Claude wrote both.

## Does the fault reach merged results?

Three of them deal dives out over a whale's own starts. We ran their programs again with dealt dives that must fit ([fits.py](../../experiments/stop-other-sea/fits.py)).

| Result | As merged | Must fit | Must fit and rest |
| --- | ---: | ---: | ---: |
| [T-1642](../failed/company-below.md), a companion starts and the hunt lasts longer | p .006 | .005 | .07 |
| [T-1229](companion-stop.md), all hunts against dealt ones | p .11 | .10 | .21 |
| T-1229, the lead, 3 to 15 min apart | p .015 | .016 | .021 |
| [T-1434](../failed/end-together.md), dives begun within 1 min end together | p .22 | .23 | .22 |
| T-1434, side check, begun within 5 min | p .028 | **.097** | .17 |

No verdict changes. T-1229 and T-1642 read hunts from clicks, which leaves the climb and the rest as room, so under 1% of dealt hunts did not fit. **The side check of T-1434, our own, loses its p of .03**, and with it the reason to test it first on new pairs. "Rest" is here the shortest pause the whale made that day.

## What would settle it

New near pairs with sound, where the last click and the climb come apart. If a listener stops after silence, and not when a companion climbs while still clicking, it may be hearing. Until then this says only that near whales may end their hunts closer together than their own habits explain.

**Limits.** One group of four whales on one occasion, and about ten tests here had used it. The hunts are reckoned from depth with fixed times to the first and last click.
