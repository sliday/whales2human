# T-1885 · Only five of 2,381 reversed calls fit another type as closely as the original

[#1885](https://github.com/DenisSergeevitch/whales2human/pull/1885) · [First plan commit](https://github.com/weals-theater/whales2human/blob/41c41c8bdf6aa052952e4817d64f4d3bba7dbb1c/experiments/reversed-forms/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/reversed-forms/plan.md) · [parent #840](https://github.com/DenisSergeevitch/whales2human/pull/840)

**The five-point enrichment prediction failed.** Reversing the three gaps of a four-click coda occasionally produced a close fit to another catalogue type. Most reversals failed the strict requirement that the new fit be at least as good as the original. The date-balanced advantage over other permutations was only 0.19 percentage points.

## What reaches another form?

Fit each type with at least ten calls in the other years by its componentwise median intervals. On each held year keep only calls that were already assigned correctly by absolute gap distance and have three distinct intervals. A transformation counts if the nearest template is for a different type and the distance does not exceed the original distance. Compare reversed order 321 with 132, 213, 231 and 312. They all preserve the duration and inventory of gaps. This extends [the catalogue agreement study](../current/type-flags.md) to a counterfactual change of shape.

| Transformation | Hits / attempts | Hit rate, dates weighted equally |
| --- | ---: | ---: |
| Reversal | 5 / 2,381 | 1.006% |
| Four controls together | 24 / 9,524 | 0.817% |

Four dates favored reversal, seven favored the other orders and 98 tied. Holding fits fixed, deleting one test date gave −0.041 to +0.224 percentage points for the difference. The only eligible call on 9 July 2013, row 1762, passed on reversal and three controls. Omitting that date makes the gain negative. The largest date, 19 July 2005 with 163 calls, gave two reversal hits against four hits in 652 control trials. Row 2927 passed only for reversal, while row 767 passed three controls and failed reversal.

## What was excluded

Of 5,291 Mediterranean rows, 1,755 were outside four clicks and 14 belonged to repeated shape sets with identical intervals on the same date and in the same area. This left 3,522 calls. Nine templates qualified in each of 16 year folds. An incorrect original assignment excluded 1,132 calls and equal gaps excluded nine more. The remaining 2,381 calls, 9,524 clicks, span 109 dates. Reversal beat the mean control on five calls and lost on 11. The program displays every year and date.

Conditioning on a good original assignment may make this test stringent. The catalogue model may have used all years. Its labels are a shared reference, with no independent assessment of biological categories. The test concerns geometry of completed annotations. It says nothing about what an animal recognizes. A fresh collection with forms assigned independently would distinguish a structural asymmetry from a fitting convention.

## Replay

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM analysed codas, CC BY-SA 4.0. Save the linked CSV outside the checkout as `$D/S782M/med.csv`. Both programs verify the [planned](../../experiments/reversed-forms/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/reversed-forms/run.py "$D/S782M/med.csv"
python3 -I experiments/reversed-forms/check.py "$D/S782M/med.csv"
```

Codex designed the comparison, wrote both implementations and ran them. A second implementation enumerated every permutation in integer nanoseconds, doubled template medians to avoid rounding and reproduced 5 reversal hits, 24 control hits and the 109-date difference. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. The six exploratory questions in this series share some recordings and cannot establish independent replication.
