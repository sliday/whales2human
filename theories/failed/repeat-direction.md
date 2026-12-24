# T02 · Was the interrupted rhythm already repeating?

**Of 89 series with another onset in the middle half, 52 matched
the next series and 51 matched the previous one.** Only 13 matched
the next alone, nearly balanced by 12 matching the previous alone.
Another 39 matched both and 25 matched neither. This makes a simple
count of repeats hard to interpret as a response to overlap.

This extends [#97](https://github.com/DenisSergeevitch/whales2human/pull/97)
and [#225](https://github.com/DenisSergeevitch/whales2human/pull/225)
with a backward comparison on [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
The same dates have been studied before. The [plan](../../experiments/repeat-direction-plan.md)
was frozen at fbf2e50. No changes after scoring.

## Compare both directions

Use three consecutive series attributed to local role 1. Compare
the central series with each neighbor. A match requires equal count
and each corresponding gap within a factor of 1.15. Take the first
other-role onset after the central start and before the next start.
Compare entry during the series with entry after its end within one
series duration. This is retrospective because the final mark is
known from annotation. Timing cannot establish an interruption.

| Date | Overlap cases | Next / prior matches | Later cases | Next / prior matches |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 1 / 1 | 3 | 1 / 1 |
| 2014-04-24 | 6 | 6 / 6 | 4 | 4 / 4 |
| 2014-04-29 | 2 | 2 / 1 | 1 | 1 / 0 |
| 2015-03-02 | 85 | 38 / 39 | 24 | 9 / 8 |
| 2015-03-19 | 13 | 3 / 3 | 0 | — |
| 2015-03-26 | 50 | 40 / 38 | 7 | 5 / 5 |
| 2015-03-31 | 1 | 1 / 1 | 0 | — |
| Pooled | 159 | 91 / 89 | 39 | 20 / 18 |

Give each of the five dates with both groups equal weight. Overlap
has a 6.49 percentage point advantage for the next series and a
16.76 point advantage for the preceding one. The planned difference
is **−10.27 points**, below the required +5. Dropping each date in
turn gives −13.84 to −0.34 points. Omitting April 29, just three
cases, nearly erases the difference. Omitting March 2 gives −11.50.

Restrict overlap to the middle half and the net difference is −1.26
points. Greedily keeping only disjoint rows gives 48 next and 46
prior matches in 86 overlaps versus 10 and 9 in 19 later entries.
The net turns positive (+7.20 points across four comparable dates),
then negative without March 26 (−8.45). Retire the proposed reliable
increase. Neither direction is stable enough to claim a behavioral effect.

Lines 75, 77, 78, 79 illustrate a new repeat after entry at 78.
Shift the window to 77, 79, 80, 81 and the same match is now in
the past. These windows share evidence. The first is dropped by
the chronological disjoint check because an earlier window already
used a line.

## Coverage and replay

Of 860 role-1 rows in 71 recordings, 137 lacked a neighbor on one
side. Of 723 centers, 157 failed the eight-second spacing rule, 31
had disputed cross-tag assignments, 331 lacked a qualifying onset
and six failed the timing guard. No additional short or self-overlapping
triples were removed. The 198 cases span 33 recordings. One primary
tag per development date, no fitting. A separate SQLite window query
with log gap ratios reproduced all 198 quadruples, both match flags,
middle membership and disjoint selection.

Run `python3 -I experiments/repeat_direction.py ../sperm-whale-dialogues.csv`
with the pinned S01 CSV outside the checkout. Each case lists recording,
prior, central, other and next CSV lines, overlap, forward and backward
matches, middle and disjoint flags. Summaries give cases, forward and
backward hits for overlap then later entry. No manual decisions.

These are partial annotations. A missing mark cannot show silence.
Local roles, onset guards and duplicate checks cannot resolve echoes,
identity, propagation or hearing. Bouts may change tempo or repertoire
over time. The backward control cannot remove every shared cause.
Test genuinely new rhythms on independently localized paired tags
with verified coverage before interpreting repeats as repair.
