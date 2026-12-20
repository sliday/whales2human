# T01 · Fast calls at the same depths on the way down and back up

**We found fast openings on 15 of 77 descents and none of the matched ascents.**
We compared the same tag on the same dive, with equal time in each 5 m depth band.
Two missed fast ascents on one date could put the result outside our statistical cutoff.
We cannot separate changes in calling from changes in detection.

We compared [depth with elapsed time](depth-clock.md) on 16 post-departure calls.
Neither rule kept an advantage when we removed one date at a time.

## The question

In [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) we
found fast marks after 16 of 87 exits from the top 10 m. For those 16
exits, we found no call starts in the minute before exit.
Surface noise or uneven annotation could hide early calls.

If depth alone sets the odds of a fast mark, we expect similar counts
at the same depths in either direction. A change in activity during a
dive could produce different counts. So could differences in body angle,
the distance between whales or the effort to find calls.

We knew the descent counts before the [plan](../../experiments/visibility-plan.md).
We chose the comparison before we counted the ascents. This is exploratory.
We used the return time to select samples. We cannot use this comparison to forecast departure.

## Pair the two parts of a dive

We used [Jacobs et al. pressure data](../../SOURCES.md#s06-depth-and-posture)
to locate the next five-second visit to the top 10 m. We excluded ten
exits without a documented return before the pressure cutoff.
We compared the first minute after exit with the final minute before return.

Within each dive we counted pressure samples in 5 m bands deeper than 10 m.
We kept the smaller count on each side, centered in time order within that band.
We required at least 20 seconds per side. All 77 pairs qualified.
Each side contributed 38.1 to 59.0 seconds per dive.
We retained 3,970.2 seconds in each direction across 12 tags and seven dates.

We used all roles in [S01](../../SOURCES.md#s01-dominica-dialogues).
We counted fifth clicks after four positive gaps.
Fast means under 500 ms from the first click to the fifth.
We counted a dive once per direction and category, regardless of repeated calls.
Several tags can record the same encounter.

| Date | Dives | Fast down | Fast up | Slower down | Slower up |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | 2 | 0 | 0 | 0 |
| 2014-04-24 | 5 | 0 | 0 | 1 | 0 |
| 2014-04-29 | 15 | 2 | 0 | 0 | 0 |
| 2015-03-02 | 8 | 5 | 0 | 4 | 6 |
| 2015-03-19 | 18 | 1 | 0 | 0 | 0 |
| 2015-03-26 | 6 | 2 | 0 | 0 | 0 |
| 2015-03-31 | 13 | 3 | 0 | 0 | 4 |
| **Total** | **77** | **15** | **0** | **5** | **10** |

We gave each date equal weight. The excess on descent was **22.07 percentage
points**. We omitted each date in turn and obtained 15.33 to 25.74 points.
Six dates favored descent and one tied. Two of 128 whole-date sign
reversals gave an excess at least this large. This descriptive comparison
assumes we can exchange directions within dates under the null.

The primary result met our thresholds. We obtained 15 versus 0 with
2 m bands and with full minutes. The first tag per date gave 12 of 46
versus 0. We required rapid vertical travel on both legs and found 14 of 76
versus 0. The minute before departure and the minute after return gave
1 versus 3 across the same 77 dives.

## What the annotations can establish

The [S22 team](../../SOURCES.md#s22-retagged-dominica-codas) marked the
same 15 descents. The two tables share recordings. With other-voice labels,
we found 7 versus 0 in S01 and 6 versus 0 in S22. On tag `sw106a` at
exit sample 99562, S01 rows 3135–3136 and S22 row 3230 differ on that count.
We retained both readings. We cannot resolve roles, echoes, sound paths
or what a second whale heard.

Observers marked starts at any tempo on 18 descents and nine ascents.
They marked slower openings on ten ascents. Only five dives had
a fifth click at any tempo on both legs. On those five we found fast
openings on four descents and zero ascents. All five came from `sw061b`
on 2 March 2015. We selected this subset after the primary result.

## How many missed fast ascents would change the result?

We kept the 15 fast descents fixed. We added hypothetical fast openings
to distinct ascents. We tried each date allocation for one and two misses.
We gave each date equal weight, so a miss matters more on a date with fewer dives.

| Hypothetical misses | First change possible | Example |
| ---: | --- | --- |
| 1 | None of the three changes below | At most 6 of 128 sign reversals (0.0469) |
| 2 | Above the 0.05 cutoff | Two on 24 April 2014 give 15/128 (0.1172) |
| 5 | Below the ten-point target | All five on 24 April give +7.78 points |
| 9 | Reversal of the average difference | Five on 24 April and four on 26 March 2015 give −1.74 points |

Five of 28 ways to place two misses by date exceeded 0.05.
All five involved 24 April 2014. We do not know the probability of those allocations.
We found no evidence that observers missed those calls.

## Later dates and a counterexample

We froze a check on the [previously scored dates](../failed/dive-state.md)
after the first comparison. We knew their departure counts. Of 43
exits outside `sw133a`, six lacked 20 seconds of matched time.
Tag `sw115b` had no eligible departure.
Both tables gave the same counts on 37 dives.

| Date | Dives | Fast down | Fast up |
| --- | ---: | ---: | ---: |
| 2015-04-01 | 14 | 3 | 0 |
| 2015-04-07 | 6 | 1 | 0 |
| 2015-04-10 | 9 | 1 | 0 |
| 2016-05-12 | 5 | 0 | 0 |
| 2016-05-13 | 3 | 1 | 0 |
| **Total** | **37** | **6** | **0** |

The later comparison **missed the planned 0.05 cutoff**.
Four dates favored descent and one tied. Even with unanimous direction
on those four dates, the smallest one-sided fraction was 2/32 (0.0625).
The equal-date excess was 16.51 points, or 12.30 to 20.63 after each
date deletion. Observers marked starts on eight descents and four ascents.
Slower openings occurred on four descents and four ascents.
No dive had a fifth click on both legs.

One additional tag contradicts a rule that fast calls occur on descent alone.
On 12 April 2016, `sw103a` gave **0 descents versus 1 ascent in six dives**.
[S22](../../SOURCES.md#s22-retagged-dominica-codas) row 3115 contains six clicks.
Click five arrived 272.26 ms after click one, about 19.97 seconds before the
return at sample 36166. The recorder was at 31.23 m at sample 35966.
S22 labels the call as nonfocal. S01 lacks this tag.

We kept the two disputed [sw133a clocks](../failed/fast-departure.md#additional-recordings)
apart. One exit lacked matched time. Both clocks gave 0 versus 0 on the
other five dives. The additional six dives on `sw114a` gave 0 versus 0.

## Did another tag pick up a missing call?

We looked for matching four-gap openings on other tags, away from the
departure windows. The [clock check](../../experiments/README.md#depth-and-detection)
gave three usable tag pairs. We calculated offsets as second tag minus first.

| Tags | Links at 2 ms | Links at 1 ms | Median offset in s (2 ms) | Range in s (2 ms) | Span in s (2 ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw119a, sw119b | 57 | 53 | −1870.1604 | −1870.1633 to −1870.1469 | 1922.48 |
| sw078a, sw078c | 11 | 11 | −2466.8383 | −2466.8862 to −2466.8232 | 153.14 |
| sw090a, sw090b | 153 | 148 | −1449.7543 | −1449.8057 to −1449.6454 | 28614.11 |

We found zero links at offsets displaced by one through ten seconds in either direction.
Of 85 exits without a marked local start
in the preceding minute, 37 lacked a link and one lacked companion pressure
coverage. Another 35 fell outside the time span of the matching calls.

For **12 exits**, we found matching calls before and after the target
minute. We found no companion start or fast fifth in those minutes in
either table. A two-second allowance at both boundaries changed nothing.
All 12 came from 31 March 2015. Four pairs of windows overlap on the
aligned clocks. The 35 windows outside the anchor span also gave zero.
A pressure trace cannot establish continuous audio coverage.

## Decision and next test

Equal time at similar depths did not remove the directional difference
in the primary sample. The later comparison fell short. We found no
continuous audio with verified clocks for the 87 original exits.
The [S07 archive](../../SOURCES.md#s07-wham-clips) provides selected
clips without a deployment key. The [S06 archive](../../SOURCES.md#s06-depth-and-posture)
provides separate array audio from 2018.

On new dates, give two observers randomized
audio windows from both sides of each crossing. Hide depth, direction
and prior annotations. Measure agreement between observers.
Compare how often they detect known calls at similar noise levels.
Report incomplete audio separately. Then test whether sound improves a forecast
from a recipient's prior movement.

[Per-dive checks](../../experiments/visibility-events.csv) · [Reproduction](../../experiments/README.md#depth-and-detection) · [Parent question](dive-intention.md)
