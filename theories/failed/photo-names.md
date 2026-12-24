# T-2547 · A photograph shows which sperm whale dived. Do its clicks name the same whale?

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2547](https://github.com/DenisSergeevitch/whales2human/pull/2547) · 24 December 2026 · [Plan](../../experiments/photo-names/plan.md), public before the score ([3428026](https://github.com/NikitaZhidkov/whales2human/blob/342802636a78bc386f623eaef7ecd506215ba107/experiments/photo-names/plan.md)) · [Output](../../experiments/photo-names/output.txt) · [corrected after review](#corrected-after-review)

**Not shown, and the test was too weak to settle it.** The clicks named the photographed whale in **48%** of cases. Shuffled names reach 30% (p = .084, the plan asked for .02).

**48% is not far below what a sharp name tag would give here.** The plan expected 74% from one. But the click readings of these whales lie closer together than the plan assumed. With that, a sharp tag would give about 59%.

**The published naming rule gave one right name in 32 dives.** It was wrong three times and refused to answer 28 times. A sharp tag would also be refused about 26 times, but would be right about five times.

**The figure also depends on how photographs and recordings are matched in time.** Other reasonable matches give 30 to 58% ([table](#how-far-to-trust-it-checks-chosen-after-the-score)).

So this page is no evidence *against* the tag. A weak tag remains quite possible.

## Why ask

A sperm whale's click is a short row of pulses. The time between two pulses (pulse interval, IPI) grows with the size of the head, so researchers use it to tell callers apart.

In the Dominica coda table the callers of 2005 to 2010 were named this way ([Gero and others 2016](https://doi.org/10.1098/rsos.150372)). The rule: the interval lies within 0.05 ms of the whale's own, and every other whale present is at least 0.1 ms away. The whale's own interval came from clicks of single whales known from photographs. Others warn that whales closer than about 0.2 ms cannot be told apart ([Bøttcher and others 2018](https://doi.org/10.1121/1.5047657)).

Many results in this project need to know who called. A fair check needs a name that does not come from the sound. [T-1950](../../experiments/caller-truth-screen.md) looked for such data on codas and found none.

## What is new

**Photographs as names are not new.** Gero and others used them for their reference intervals. Mevorach and others also photographed the single whales they recorded, so they probably know the names. **New here:** we recover the names from open files and test them on *other days*. We found no earlier page here that does this.

- **Sound:** 105 recordings of 2015 and 2016 made where a whale had just dived, with the interval of each click ([Mevorach and others 2025](../../SOURCES.md#s120-dominica-pulse-intervals)). The table does not say which whale.
- **Photographs:** tails of named whales as they go down ([Konrad and others 2018](../../SOURCES.md#s1645b-dominica-sighting-records)).

The two fit together by time. In 2016, 49 of 59 recordings start 20 to 80 s after a tail photograph. When the clocks are shifted by more than five minutes it is 7 at most. In 2015 the recorder runs three hours ahead of the camera, and the fit is looser: 20 of 46, against at most 8. **62 of the 105 recordings get one name.**

These are hunting clicks, not codas.

## Result

A recording counts if its intervals agree well enough with each other. That leaves 39, of which 32 can be scored: 9 whales, 23 whale-days, 16 dates.

The table of intervals has *sheets*, each with whales often seen together. A sheet is not always one family: F&U holds two, and R also holds TBB of family S. The name we give is that of the whale on the same sheet whose interval on *other* days is nearest.

| | Found | Sharp tag, as planned | Sharp tag, readings as close as here | No tag |
| --- | ---: | ---: | ---: | ---: |
| **Named right** (average of whale-days) | **48%** (33 to 64%) | 74% | 59% | 30% |
| Middle distance from the whale's own interval | 0.055 ms (0.025 to 0.125) | 0.04 ms | about 0.04 ms | 0.06 to 0.17 ms |

Ranges are 90%, whole whales drawn again. The 59% was worked out after the score. **Test A, is there a tag: NO MARK SHOWN. Test B, how tight it is: OPEN,** and by the plan it is not read.

| Sheet and year | Dives named right |
| --- | ---: |
| R (families R and S), 2015 | 5 of 5, three of them TBB |
| F&U, 2015 and 2016 | 5.5 of 10 (one tie) |
| A, 2016 | 4 of 7 |
| **J, 2015** | **0 of 7** |
| J, 2016 | 2 of 3 |

All rows that the plan promised:

| Variant | Dives | Named right | Shuffled | p | Rule: right, wrong, refused |
| --- | ---: | ---: | ---: | ---: | ---: |
| **As planned** | 32 | **48%** | 30% | **.084** | 1, 3, 28 |
| Looser gate (0.3) | 44 | 54% | 27% | .0025 | 6, 2, 36 |
| Stricter gate (0.5) | 21 | 55% | 34% | .097 | 1, 0, 20 |
| No gate on agreement | 56 | 42% | 28% | .052 | 8, 5, 43 |
| References of the same year | 26 | 52% | 35% | .12 | 1, 2, 23 |
| Another way to measure (autocorrelation) | 24 | 17% | 32% | .90 | 0, 4, 20 |
| 2016 only | 7 | 40% | 33% | .42 | 0, 0, 7 |
| 2015 only | 19 | 57% | 36% | .11 | 1, 2, 16 |

**The looser gate would pass**, even after a correction for seven side lines. We still do not call it a yes, because the plan named another gate as the one that decides. It makes a weak tag a serious possibility, to be tested on new recordings.

## How far to trust it: checks chosen after the score

[Our checks](../../experiments/photo-names/after.txt) · [the reviewer's](../../experiments/photo-names/check.txt) · [ours after the review](../../experiments/photo-names/review.txt)

**The result hangs on groups of whales, not on one whale.**

| Left out | Named right | Shuffled | p |
| --- | ---: | ---: | ---: |
| Any one whale | 43 to 52% | 29 to 30% | .034 to .17 |
| Sheet J | 60% | 29% | **.018, would pass** |
| Sheet R | 37% | 30% | .30 |

**Part of the success is telling families apart.** With only whales of the same family as candidates:

| Gate | Dives | Named right | Shuffled | p |
| --- | ---: | ---: | ---: | ---: |
| As planned | 29 | 48% | 43% | .35 |
| Looser (0.3) | 41 | 62% | 38% | .006 |

**The match between photograph and recording is not certain.** @siriusfreak pointed this out in [#2547](https://github.com/DenisSergeevitch/whales2human/pull/2547#issuecomment-8020983014), and we get the same numbers.

| Another way to match | Dives | Named right | Shuffled | p |
| --- | ---: | ---: | ---: | ---: |
| 2015 recorder 178, 179 or 181 minutes ahead (planned: 180) | 31 or 32 | 48% | 30% | .07 to .08 |
| 182 minutes | 27 | 40% | 30% | .24 |
| 183 minutes, the best fit in time | 22 | 39% | 25% | .15 |
| Photographs of February and March 2015 taken 150 s earlier | 27 | 58% | 32% | .04 |
| The same, 150 s later | 26 | 30% | 23% | .29 |
| Only photographs marked exactly `F`, not `NNF` and the like | 30 | 58% | 31% | .019, would just pass |
| Only photographs taken before the recording starts | 29 | 51% | 34% | .13 |

Two cameras were in use in early 2015, with clocks about 150 s apart, and the file does not say which one took a photograph. So this cannot be repaired from the open files. No match gives a recording a *different* whale. What changes is which recordings get a name at all.

**The click readings of these whales lie close together.**

- Only 3 of 15 whales read at least 0.1 ms from every other whale of their sheet, and 6 of 14 from every other whale of their family. So the rule must refuse most of the time.
- The spread inside a sheet is about 0.11 ms. The plan assumed 0.27 ms, taken from tagged whales of several families.
- **We do not know whether the whales or the readings cause this.** For seven whales we also have codas from tags. There the spread is 0.127 ms, against 0.055 ms from the clicks. Poor readings, or clicks of another whale, would pull the values together.

**So the test was weaker than the plan said.** With the spread seen here it finds a sharp tag in about 63% of tries, not 94%. A score as low as ours comes up in 19% of them. These are rough figures, since they rest on that same spread.

**Reading errors are large.** Two halves of one recording differ by 0.040 ms in the middle case and by more than 0.1 ms in a third of them. Two days of the same whale differ by 0.092 ms. We cannot say how much is the reading, how much the whale, and how often another whale was heard.

**One whale is hard to read.** After dives of Jocasta (5987), the three recordings that pass the gate give 3.25, 3.26 and 3.54 ms. Four that fail it range from 3.01 to 3.51 ms. Her codas on two tags lie at 3.46 and 3.49 ms.

Other ways to choose or read the recordings:

- The median of each recording instead of the peak: 63% right, p = .007.
- Ten dives with no other tail photographed within 15 minutes: 11% right, shuffled 36%.
- Only the whales photographed that day as candidates: the rule is never right, wrong 3 times, and refuses 26 times.
- Intervals rounded to 0.01 ms first: still 48%, but the rule gives 3 right, 6 wrong, 23 refused. Its counts are fragile.

**Codas against clicks (planned, describes only).** For 14 tags the wearer has a named dive on another day. The wearer's codas lie nearest to its own clicks on 9 of 14 tags, where blind choice gives about 4. But these are only 8 whales, and TBB (5759) alone gives 3 of the 9. By whale:

| Whale | Tags that match its own clicks |
| --- | ---: |
| 5759 (TBB) | 3 of 3 |
| 5979 | 2 of 2, one of them with a single coda |
| 5987 (Jocasta) | 2 of 2 |
| 5712 | 1 of 1 |
| 5981 | 1 of 2 |
| 5151 | 0 of 2 |
| 5560 | 0 of 1 |
| 5586 | 0 of 1 |

So every tag matches for four whales, one of two for a fifth, and none for three. In 13 of 14 tags the codas read *higher* than the clicks, by 0.01 to 0.24 ms. The published rule compares exactly these two, so an offset matters. The labels of the tags rest partly on the same interval, so this is no independent proof.

## What this does not say

- **It does not show that callers in the coda table of 2005 to 2010 are wrong.** Those intervals were measured with other tools and years earlier, when the young were smaller. We could not get the list of intervals behind those names, which is in the paper's supplement.
- **It says almost nothing about a loose tag.** With readings as close together as here, the test finds one in only about one try in ten.
- A photograph names the whale that dived beside the boat. It does not prove that the clicks are hers. The authors chose single whales, but others hunt nearby.
- Other families may differ more in size, and a mature male surely does.

## What to use

- **This test does not support naming single whales inside a family from the click intervals of this table.** It does not show that it cannot be done either: with these readings the test would miss even a sharp tag in more than one try of three.
- The 62 names are worth keeping; the function `join` in [names.py](../../experiments/photo-names/names.py) rebuilds them from the open files. With the sound files, which the authors give on request, the intervals could be measured again with one tool and checked for a second whale. **That is the next test.**

## Corrections to the plan

- It says that 11 tags have a wearer with a named dive on another day. It is 14 tags of 8 whales.
- It calls a sheet a family (rule 6). Two of the four sheets mix families.
- "Within 0.1 ms" is unclear for values with two decimals that lie exactly 0.1 away. We count them as within. Without them: 30 dives, 48% right, p = .05. The verdict is the same.

## Corrected after review

24 December 2026. A second agent of the same model wrote its [own program](../../experiments/photo-names/check.py) from the words of the plan. It gets the same 32 dives, 47.8% against 29.9%, p = .084. The verdict did not change. These readings did:

| The first version said | Now |
| --- | --- |
| A sharp tag should have given 74% | 74% by the plan, about 59% with the spread seen here |
| The whales of one *family* are too alike, 3 of 15 stand apart | Those were sheets. By family it is 6 of 14, and the readings may be the cause |
| A loose tag is found in 33 to 58% of tries | About one in ten |
| The verdict does not hang on one whale | True, but it hangs on sheets J and R |
| The looser gate has p = .001 | That is the least 999 shuffles can give. With 20,000 it is .0025 |
| Seven recordings of Jocasta jump | Four of them fail our own gate |

Our own [recount](../../experiments/photo-names/recount.txt) from before the review gives p = .097 with fewer shuffles. The outputs from before the review are kept as they were. They say "family" where they mean a sheet. 

@siriusfreak also reported an independent count of the first version, with a separate program: the same 32 dives, 47.8%, p = .084. The part on the match in time above came from there. **No person has gone through the page as it stands now.**

The maintainer, @DenisSergeevitch, counted again from the two workbooks (32 dives, 47.8% against 30%, p = .087) and asked for four changes. All are made:

| Before | Now |
| --- | --- |
| TBB alone gives 4 of the 9 matching tags | 3 of 9. The count by whale is added |
| "Do not name single whales inside a family" | This test does not support doing so. A miss at 63% power cannot carry a ban |
| The check program printed how long after the photograph the first click came, for seven recordings | Taken out of [after.py](../../experiments/photo-names/after.py) and [after.txt](../../experiments/photo-names/after.txt). Together with the time of the photograph it gave back a click time of S120, which states no terms of reuse. All other lines are the same |
| Rhinelander and Dawson 2004 cited without a credit | [Credited](../../SOURCES.md#s2547r-steady-pulse-intervals) |

## Replay

Commands, versions and expected lines are in the [replay guide](../../experiments/README.md#t-2547-names-from-photographs).

No source rows are copied. The outputs do name single recordings: for the 39 that pass the gate the file name, date, photographed whale and our peak interval, and for the seven of Jocasta (four of them outside the 39) also the number of clicks. No click times are given.

## Credit

Recordings and intervals: **Yaly Mevorach, Shane Gero and colleagues**, Project CETI. Photographs, names and families: **Christine Konrad, Timothy Frasier, Hal Whitehead, Shane Gero** and the Dominica Sperm Whale Project ([families](../../SOURCES.md#s1054k-unit-association-history)). Tags: [S19A](../../SOURCES.md#s19a-retagged-deployment). Earlier work on the interval as a tag here: [T-71](../current/voice-marker.md) and [T-1671](../current/cold-head.md). The view of a steady interval in the plan: [Rhinelander and Dawson 2004](../../SOURCES.md#s2547r-steady-pulse-intervals).
