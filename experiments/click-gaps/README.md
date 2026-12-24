# When the click list falls silent, is the whale at the surface?

**After eight minutes without a listed click, yes: 119 of 119 gaps off Dominica and 206 of 209 off Norway hold a visit to the surface.** The depth comes from the tags themselves.

**But off Norway eight minutes is too long.** The gap around a rest is often shorter there. The rule misses 40 of 222 rests and joins the two dives around them. **Six minutes works in both places:** 263 of 267 gaps off Norway and 119 of 119 off Dominica are surface visits, and 10 of 222 and 0 of 122 rests are missed. We chose six minutes after seeing the score. Gaps of two to four minutes are mostly no visits.

**The list lacks some whole dives, and that was known.** @gulldan [found it and filled them in](../../theories/failed/companion-wait.md) in T-1326: 105 of 105 silences of 5 to 60 minutes held a surfacing, 2 of 11 of an hour or more a dive. @yesetsissenov counted six of 161 deep dives with [almost no clicks](../behaviour-labels/README.md). We found the same dives again without knowing it. **New here:** Norway, the limit of six minutes, and [what the missing dives do to eight merged results](#what-the-missing-dives-do-to-merged-results). All keep their conclusions.

T-2438 · [#2438](https://github.com/DenisSergeevitch/whales2human/pull/2438) · @Danikanik with Claude · 24 December 2026 · Check of a rule, no result about communication

## Why

Many tests here read dives from the click table [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), which has depth only where there is a click. [T-1930](../../theories/current/strangers.md), [good-hunt](../good-hunt/recount.py) and others begin a new hunt after 480 s of silence, [T-1420](../../theories/failed/caller-ascent.md) after 120 s. [#2347](https://github.com/DenisSergeevitch/whales2human/pull/2347) by @SeiOkami showed that 21 of 31 gaps between the two limits leave too little time to surface, and asked for a check with continuous pressure. [S06](../../SOURCES.md#s06-depth-and-posture) has it for Dominica, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) has one depth a minute for 2019 off Norway.

## Norway, planned

[Plan](norway-plan.md), pushed at [de4e2ce7f](https://github.com/Danikanik/whales2human/commit/de4e2ce7f) before the score. 14 tags on 13 whales. A visit is a minute mark above 20 m.

| Gap | Visits | Mean over whales (one-sided 95% limits) | Planned verdict |
| --- | ---: | ---: | --- |
| 480 s or more | 206 of 209 | .981 (.955 to 1) | the rule holds |
| 120 to 480 s | 80 of 128 | .561 (.422 to .679) | often visits |

| Length of the gap, min | 2 to 3 | 3 to 4 | 4 to 6 | 6 to 8 | 8 to 10 | 10 to 15 | over 15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Visits | 5 of 36 | 6 of 13 | 12 of 21 | **57 of 58** | 47 of 48 | 132 of 134 | 27 of 27 |

**The plan used 20 m, while Dominica was read at 5 m.** @siriusfreak pointed this out before seeing the Norway score, which was already made. At 5 m, added afterwards, the numbers are 203 of 209 (mean .969, limit .94) and 70 of 128, the same as at the planned 10 m. The rule holds at each depth.

One depth a minute can miss a short visit. In 10 of the 48 short gaps without one there was time for it at 4 m/s. No Norwegian dive below 250 m lacks its clicks (228 dives).

## Silent and still deep

*Added on 24 December, no plan.* Tests of a companion's silence need whales that fall silent and stay down. Otherwise silence and climb cannot be told apart. On the 17 paired tags off Dominica counted in [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501) (still open) no silence of four minutes or more that began at 250 m did that (0 of 103). Elsewhere off Dominica two did, both on `sw15_085a`, a tag outside those pairs: 283 s from 728 m and 271 s from 788 m, rising by 3 m at most ([output](output.txt)). Off Norway a few did ([program](silent_at_depth.py)):

| Silent for at least, from 100 m or deeper | Silences | Still within 30 m of that depth, or below | of these with another tagged whale clicking |
| --- | ---: | ---: | ---: |
| 2 min | 55 | 14, nine of them on 243a | 1 |
| 4 min | 21 | 4 | 0 |
| 8 min | 13 | 2 | 0 |

So these tags cannot say either whether a companion answers the silence itself. Depth is one value a minute here, so shorter silences are not counted. **All four tags with such silences (241a, 241b, 243a, 259b) were in sonar experiments**, and we did not check which silences fell into a sonar run. A gap in the list is not proof that the whale was silent.

## Dominica, looked at without a plan

| Gap between two listed clicks | Gaps | Whale above 5 m during the gap |
| --- | ---: | ---: |
| 480 s or more | 119 | **119** |
| 120 to 480 s | 4 | **0** |

| Seen from the depth record | |
| --- | ---: |
| Rests above 20 m between two dives below 250 m | 122 |
| of these with a gap of 480 s or more | **122** |
| Dives below 250 m inside the list | 101 |
| of these without any listed click | **3** |
| Last click to the surface, median (middle 90%) | 6.0 min (4.9 to 7.6) |
| Leaving the surface to the first click | 3.0 min (0.7 to 5.7) |

- **The 120 s rule breaks four dives in two.** Three of the four gaps begin at 730 to 790 m. This agrees with #2347. Four gaps are too few for a rate.
- **A gap is not the length of a rest.** It holds the last ascent and the first descent, about nine minutes together, and they vary by several minutes.
- **A gap is not proof of silence.** In the three dives the whales rose, sank and tilted near the bottom as in their other dives of the day ([silent_dives.py](silent_dives.py)). That looks like hunting, and a hunting sperm whale clicks. So the list probably lacks their clicks. We have no sound to prove it.
- **The speed limit of #2347 is safe here.** No whale climbed or sank faster than 2.2 m/s over a minute. That page allows 4.

## What the missing dives do to merged results

Three dives are missing: `sw14_119b` at 9,653 to 13,086 s and 13,650 to 17,300 s, `sw15_078c` at 27,720 to 30,156 s. We put them back as even, made-up clicks. Their times come from the pressure and from how far the first and last click lie from the surface in the whale's other dives ([fill.py](fill.py)). The programs run unchanged on the filled list ([with_dives.py](with_dives.py)). No plan. Six of these studies are by others.

| Result | As merged | Dives filled in |
| --- | --- | --- |
| [T-1229](../../theories/current/companion-stop.md), a companion falls silent and the hunt ends sooner | −1.27 min, p .038 | −1.20 min, p .028 |
| the same, whale's own dives dealt again | p .101 | p .087 |
| [T-1326](../../theories/failed/companion-wait.md), stays beside a clicking companion are shorter | −1.2 min, p .009 and .018 | −0.8 min, p .037 and .085 |
| [T-1642](../../theories/failed/company-below.md), a companion starts and the hunt lasts longer | +1.25 min, p .006 | +1.08 min, p .012 |
| the same from ten minutes before the start | p .048 | p .096 |
| [T-1351](../../theories/current/hunt-together.md), companions hunt in the same minutes | +.386, away from shared clicks +.291 | +.386, +.272, p ≤ .0006 |
| [T-1362](../../theories/current/first-click-cue.md), second whale already gone before the first one clicks | 14 of 38 | 15 of 40 |
| [T-1369](../../theories/failed/companion-depth.md), a companion's last depth tells the next one | slope +.274, p .002 | +.301, p .0007 |
| [T-1401](../../theories/current/shared-layer.md), whales together share a hunting depth | +.36, p .015 | +.37, p .013 |
| [T-1930](../../theories/current/strangers.md), strangers against T-1351 | +.015 | +.015 |

- **T-1326 had this already.** Its page gives −0.8 min, p .038 and .187 for lists filled from ten tags.
- **T-1642 crosses a line of its plan.** With p .096 its table reads "a lead on company" and no longer "no lead on the clicks". Its later test on four other whales failed, so its conclusion stands.
- **Do not simply leave the two tags out.** That also drops their real dives, and T-1229 then shows p .010. This is a loss of cases, no gain.
- **Not judged:** studies of rhythm, since made-up clicks have none, and programs that need other files. T-1328 stops on a check of its own.

**[T-1667](../../theories/current/listener-map.md)** with 119b cut before the missing dives: p .036 becomes .072, and .55 after trimming .15. Its page had already taken that pass back. **[T-1376](../../theories/current/dive-memory.md)** has pauses of up to 14 hours, where dives may be missing too. Without pauses over 1, 1.5, 2 or 3 hours p stays ≤ .0004.

**With six minutes in place of eight** four merged results that read hunts from this table keep their verdicts. T-1376: silence and depth p .0002, length p .022, where its rule asks for .017. T-1387: still not shown. [T-1229](../../theories/current/companion-stop.md): 1.27 minutes both times, p .035 after .038. T-1930: strangers in step pass for companions in 55% (scatter), 32% (slide) and 4% (shuffle) of studies, before 52, 30 and 5%. T-1362 waits for five silent minutes, not eight. With six it is 14 of 37. T-1351 uses no such limit. [six_minutes.py](six_minutes.py) runs them.

**Corrected:** an earlier version of this page said that T-1362 gave the same 14 of 38 with six minutes. Our program had not changed the limit which that test uses.

## How sure

- **Six minutes is a choice after the score.** Another place with depth has to test it. Dominica has no gap between five and eight minutes, so it cannot tell the two limits apart.
- **Norway 2019 was a trial with sonar.** That can change how long whales stay up. It does not change whether a gap was a visit.
- **Do the records fit together?** Dominica: for 21 tags the depth listed with a click and the depth of the tag at that second differ by 1.4 m or less (median of each tag). Two tags were left out. `sw16_134a` (309 m) is in the click table a male off Norway. The whale of Dominica stands there as `sw16_134ad` ([SOURCES.md](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), and with its clicks the depths fit as those of 115b do (times .984 the difference is 0.7 m). An earlier version said that the name holds two deployments. With both tags in, 122 of 122 gaps over 480 s and 0 of 4 between 120 and 480 s are visits. `sw16_115b` (8 m) shares the clock but has another scale of depth: times .987 the difference is 0.5 m, as @siriusfreak found. It has no gap over 120 s, so nothing changes with it. Norway: 0.08 to 0.24 m after one shift for each tag.
- **The errors known in S06 do not matter.** The raw files and those repaired with [#2428](https://github.com/DenisSergeevitch/whales2human/pull/2428) give the same Dominica gaps.
- **Second programs** ([Dominica](recount.py), [Norway](norway_recount.py)) work from the depth to the clicks and give the same counts. Claude wrote all of them. @siriusfreak [rebuilt the Dominica counts](https://github.com/DenisSergeevitch/whales2human/pull/2438) from the full records with separate code and got the same.
- The Azores, the Gulf of Mexico and the other places of the table are not checked.

## Run

Python 3.12.16, numpy 2.2.6, scipy 1.18.1, pandas. `clall.txt`, 24 prh files of S06, pinned in [inputs.sha256](inputs.sha256), and `Supplementary_data.Rdata` of S160W. Norway needs rdata 1.1.0 as well. A minute or two each.

```sh
python experiments/click-gaps/click_gaps.py "$D/clall.txt" "$D/S06"   # 119 of 119, 0 of 4, 122 of 122
python experiments/click-gaps/recount.py "$D/clall.txt" "$D/S06"
python experiments/click-gaps/long_pauses.py "$D/clall.txt"           # T-1376 without long pauses
python experiments/click-gaps/silent_dives.py "$D/clall.txt" "$D/S06"
python experiments/click-gaps/fill.py "$D/clall.txt" "$D/S06" "$D/dives"                                # writes the made-up clicks
python experiments/click-gaps/with_dives.py "$D/dives" experiments/companion-stop/companion_stop.py "$D/clall.txt"   # T-1229
# the same with companion-stop/checks.py, companion-wait/recount.py (--score at the end), company-below/company_below.py,
# hunt-together/hunt_together.py, first-click-cue/recount.py, companion-depth/companion_depth.py, shared-layer/shared_layer.py, strangers/replay_1351.py
python experiments/click-gaps/norway.py "$D/clall.txt" "$D/Supplementary_data.Rdata"          # 206 of 209, 80 of 128
python experiments/click-gaps/norway_recount.py "$D/clall.txt" "$D/Supplementary_data.Rdata"
python experiments/click-gaps/silent_at_depth.py "$D/clall.txt" "$D/Supplementary_data.Rdata"   # 14 of 55, 4 of 21, 2 of 13
python experiments/click-gaps/six_minutes.py 360 experiments/dive-memory/dive_memory.py "$D/clall.txt"   # also good-hunt, companion-stop, first-click-cue, strangers
```

For T-1667, copy `experiments/listener-map`, set `END` in its `data.py` to `{"sw15_078c": 16346, "sw14_119b": 9600}` and run `gap.py listener_map` and `gap.py trimmed` as in its [replay](../README.md#listener-map).

[Output](output.txt). Credit: Tiago A. Marques and the tag teams (S429C), Jacobs et al. and the Dominica Sperm Whale Project (S06, CC BY 4.0), the 3S project and the authors of S160W.
