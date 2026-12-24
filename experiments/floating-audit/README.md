# T-2417 · Do published results change when S06 records end where the tag came off the whale?

**We know of two verdicts that turn by the word of their own plans, T-428 and T-509.** Each hangs on one tag of 2 March 2015. Of 348 programs on the depth records of S06 that we could test, 107 (31%) print other numbers when sixteen records are cut there. In most of them only counts move. 190 more programs were not tested.

**T-428: its published direction rested on one dive that the record does not show to the end.** Without that dive its rule reads "refuted", with it "inconclusive". We do not call the idea refuted: seven dives after a coda, five of them from one whale, cannot decide it. An earlier version of this page did, and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2417) showed by an independent recount why that is too strong.

@Danikanik with Claude Code (Opus 5.6) · [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417) · 24 December 2026 · [Plan](plan.md), public before the first run · [Every command](commands.csv) · [T-428 in four versions](dive-depth.txt)

## Why

Sixteen of the 27 depth records of [S06](../../SOURCES.md#s06-depth-and-posture) go on after the tag had left the whale at 130 to 610 m. It floats up for 7 to 45 minutes and then lies at the surface. @boris-timofeenko showed this in [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953), after six cases in T-298, and rechecked the programs of its author. Nobody had looked at the others.

## What ran

The 806 published commands that read S06 at `4ba6d7d26`, each as it is and with the sixteen records cut. The list and the runner are those of @sergey-nechaev in [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032), only the repair is another one ([floating.py](floating.py)).

| Result | Commands |
| --- | ---: |
| Same output | 332 |
| Other output | 134 |
| Stops with an error once the records are cut: `prefix-overlap/coverage_check`, `shallow-search/influence`, `woken/score`, `paired-turn-cue/turn` | 6 |
| Not tested: input or library missing, stopped, over two minutes | 271 |
| Reads no depth of S06 after all | 63 |

## The verdicts that turn

### T-428, a deeper dive after codas

[T-428](../../theories/current/dive-depth.md) by @Takexito asks whether other whales' codas at the surface foretell a deeper next dive.

| Records | Dives | Gain with the cue, m² | Cue coefficient above zero | Verdict by the plan |
| --- | ---: | ---: | ---: | --- |
| As published | 67 | −74 | 7 of 7 folds | inconclusive |
| Faults mended ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927), run by [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)) | 68 | +44 | 7 of 7 | supported |
| Cut | 59 | −338 | 1 of 7 | **refuted** |
| **Cut and mended** | 60 | −297 | 1 of 7 | **refuted** |

- **No floating stretch entered the numbers.** The seven dives after a coda stay the same. What goes are eight others, during which the tag came off. In all eight the greatest depth was read 104 to 1,441 s before that. The rule of the plan drops them, since the record ends before the whale is back at the surface.
- **One of the eight does it all** ([one_dive.py](one_dive.py), [output](one-dive.txt)). The tag of 061b came off 18 minutes into its last dive, at 416 m. Its greatest depth so far was 480 m, the dive before went to 1,049 m. So 480 m is a lower limit. Taking out only this dive gives "refuted" (1 of 7 folds). Cutting all but this dive gives "inconclusive" (7 of 7). Taking out only the dive of 106a gives "supported". The other six turn nothing.
- **Chance does the same.** Eight dives without a coda taken out at random, 1,000 times: 31% supported, 56% inconclusive, 13% refuted, and refuted only when the dive of 061b was among them.
- **What it means.** Dropping a dive whose depth is unknown is right. But most dives after a coda come from 061b on one day, so the cue works as a mark for that whale and day. Its effect is not identified, as the page of T-428 already said. We add a dated note there and change neither its status nor its entries in LOG and index.
- **The paired dive** that the page puts back as a check (090a and 090b) has the same flaw: the tag of 090b came off during it.

### T-509, fast search clicks before a departure

[T-509](../../theories/current/shallow-search.md) by @Waland2 asks whether fast search clicks foretell that a shallow companion leaves. Its [plan](../shallow-search/plan.md) says to "retire this adjustment here for no saving or a loss" once the minimum counts are met.

| Records | Forecasts | Departures after fast and slower windows | Saving with the pace | Verdict by the plan |
| --- | ---: | ---: | ---: | --- |
| As published | 68 | 14 of 37, 9 of 31 | +.001716 | inconclusive |
| **Cut** | 61 | 14 of 33, 9 of 28 | −.001362 | **retire** |

- **The minimum counts still hold:** 30 forecasts, eight of each pace and three dates with both outcomes.
- **All seven forecasts that go** lie after the tag of 061c had come off. [#1798](https://github.com/DenisSergeevitch/whales2human/pull/1798) found the same from likely wear.
- **What it means.** This is the word of the rule and no evidence that fast clicks say nothing. The page of T-509 already published this loss, as its own check without the late windows of 061c. We leave its status to its owner.
- An earlier version of this page listed T-509 under the verdicts that stay. @DenisSergeevitch [found that in review](https://github.com/DenisSergeevitch/whales2human/pull/2417).

## Verdicts that stay, with a sentence or a side result that does not

| Study | As published | Cut |
| --- | --- | --- |
| [T-1434](../../theories/failed/end-together.md), [T-1528](../../theories/failed/same-depth.md), [T-1667](../../theories/current/listener-map.md), ours | | see [#2407](https://github.com/DenisSergeevitch/whales2human/pull/2407) |
| `rare_turn.py --grid`, clicks as scored | gain +.0079, 3 of 3 dates | −.0081, 2 of 3. "Not supported" both times |
| [W02, later dates](../../discoveries/dive.md#later-dates-sensitivity-check) | 9 of 9 and 4 of 9 | **The same.** Only a side check moves, trips that end 30 minutes or more before the record does: 14 trips, "held", to 12, "weakened" |
| `pressure-tempo`, own calls | slope +.025, p .60 | −.002, p .98 |
| `dive-in-step` | +.410 and −.050 | +.416 and −.026 |

**The other programs in which a word of verdict moved.** The sorter flags 13 commands of 11 programs. Four are named above (`dive_depth`, `rare_turn`, `w02_later`, `listener_map`). In the other nine commands the word is not a verdict:

| Program | What moved |
| --- | --- |
| `stroke_pause --details` and three runs of `stroke_pause_check` ([T-426](../../theories/current/stroke-pause.md)) | "inconclusive" both times. One cue case of 106a goes, of 95. Mean gain +.0000687 to +.0000702, folds above zero 3 to 2 of 6. The flagged words are in lines of counts |
| `click_pressure --details` | Its comparisons of minutes: 274 to 273, wins 1 and 1 |
| `dive_anchored` | 78 dives to 76, p .27 both times. The line for 12 May 2016 goes |
| `first_down_dominica` | The order of dives by 091a and 091b stays 2 to 2. One entry without a dive goes |
| `recipient_pace --transfer` | One turn of 12 May 2016 goes, 24 to 23. All nine turns that pass every check stay |
| `restart-dose/audit --trials` | Trials only. Its slope over 300 s is −2.2 (p .26) and −1.5 (p .41) |

## Are the moments right?

The click table [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) gives a check that does not use depth or posture. Its teams marked the wearer's own clicks by ear and eye. On nine of the sixteen tags the marks stop between 4 and 64 s after the moment, each time out of a hunt with 830 to 1,100 clicks in ten minutes. On a tenth they stop 70 s before it. No tag has marks later than 64 s after it ([last_clicks.py](last_clicks.py), [output](last-clicks.txt), added after the audit). So the moments hold to about a minute, and the click table does not go on after the tag had come off. **One thing to mind there:** the last hunt of such a record ends with the tag and not with the whale.

## Against the plan

- **Forecast:** at least a quarter of the tested programs differ (31%), at most five verdicts change (two known). Both held. Counted over all 538 programs that read depth, tested or not, 20% differ.
- **The sorter also uses p = .025,** the limit of several plans here. The plan named only .05 and .01.
- **Reading:** I read the changed totals of the commands that the sorter flags (a word of verdict, a sign, or a p across .05, .025 or .01), and the first and last changed lines of the others. I opened the page or the plan of the studies named above, not of every study whose numbers move by more than 5%. The plan had promised that.
- **Added after the first runs:** both corrections together for T-428.
- **Clean-up:** some commands failed at first because one table goes by several names here. They ran again. T-1931, where one of our own tests passes its limit once the records are cut and still fails its checks, is not on `main` and not counted here ([#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931)).

## Limits

- **271 commands are untested**, and six stop with an error when cut. They are not a random part: most lack an input file or a library for sound or tables, so work on recordings is under-represented. A floating tag can matter there too. `woken/score` belongs to T-1493, which #1953 rechecked with the calls cut as well.
- The moments are good to about a minute.
- **Nine more records run on.** [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) now lists 25 off times, after @sergey-nechaev pointed to `deployments.csv` of T-1632. Three of the nine came off below the surface (`sw16_133b`, `sw16_134a`, `sw16_115b`). T-428 reads the same with all 25. The other programs here ran with sixteen.
- **Only the depth and posture records are cut,** not the calls in S19A. That matters for `sw14_106a` alone: 25 calls marked as the wearer's own and 34 of others stand after its tag had come off, while it rose without moving. So either those marks are wrong or the whale stayed near. #1953 lists them. Programs that count calls after that moment need their own cut.
- Cutting drops the last dive of a record even where it was real until the tag came off.
- The same output does not show that a study is right, and a lost verdict is no evidence for the opposite.
- One agent ran and read this.

**For new work on S06 depth:** end the records at the 25 moments of [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) and mend the faults of [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927).

## Repeat it

Needs `audit.py` and `commands.csv` of #2032 at [`795b46f4d`](https://github.com/DenisSergeevitch/whales2human/tree/795b46f4d/experiments/fault-audit), now on main, in one folder `A` (we only changed the number of runs at a time), with `floating.py` beside them under the name `mended.py`. Inputs in `D` as described there. Python 3.12.16, numpy 2.2.6, scipy 1.18.1, pandas 3.1.2.

```sh
python3 floating.py run experiments/dive_depth_check.py "$D"      # one program, records cut: gain -338.441278
python3 experiments/floating-audit/one_dive.py "$D"                # which dive turns T-428
python3 "$A/audit.py" run "$D" WORK                               # everything, three hours of processor time
python3 experiments/floating-audit/sort_runs.py "$A/audit.py" WORK commands.csv
```
