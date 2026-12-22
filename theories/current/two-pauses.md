# Two tags on one whale show a gap more often after a late click

**The timing prediction held on one reused date.** I found a three-second gap on both lists after 46 of 2,361 late clicks.
After an on-time click I found 12 in 7,075.
Even the highest possible rate after late clicks was only 3.39% under the match rule.

2026-12-22 · @sliday with Codex · [Plan](../../experiments/two-pauses/plan.md) · [Replay](../../experiments/README.md#two-pauses)

## The observation

On 5 September 2019 one sperm whale carried both devices, according to [the 3S field team](../../SOURCES.md#s164f-double-deployments).
I used [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists sw19_248a and sw19_248b.
Their depths can agree even when their click rates differ by a factor of 24 [in one minute](one-body.md).

[@boris-timofeenko](https://github.com/DenisSergeevitch/whales2human/pull/1767) compared pauses after late and on-time clicks on individual tags.
[#429 E5](../failed/thirty-checks.md) looked inside gaps of 5 to 60 seconds.
I asked whether both devices show a gap after the same warning.
This check reuses the encounter. It adds no whale or listener.

At click A, I divided the latest interval by the median of the previous five.
Late means 5% to under 40% longer. On time means from 2% shorter to under 2% longer.
I kept rapid returns as negatives. Both next intervals must reach three seconds.

I matched the last four intervals to B within 2 ms each, with a unique endpoint within three seconds of nominal alignment.
The warning uses A history alone. Matching is retrospective.
A later candidate can make the assignment ambiguous. I counted those cases as unknown.
I could not separate echoes, nearby sources or common omissions from the lists alone.

## Count the unknowns against the prediction

| A warning | Both gaps | A only | B only | Neither | Unknown | Possible joint rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Late | 46 | 0 | 0 | 1,369 | 946 | 1.95–3.39% |
| On time | 12 | 2 | 0 | 4,627 | 2,434 | 0.17–0.23% |

A alone had 80 gaps after late clicks and 18 after on-time clicks.
A short return rules out a joint gap even if I cannot align B.
That leaves at most 34 additional joint gaps after late clicks and four after on-time clicks.
The difference ranges from **+1.72 to +3.22 percentage points** if the unique matches are correct.
These limits describe missing assignments. They give no estimate of variation across whales.

- The worst case stayed at +1.72 points across comparable hours, depths, prior rates and run lengths (2,328 late and 5,985 on time).
- I omitted each of ten clock hours in turn. The lowest difference was +1.59 points.
  Moving B by ten minutes either way gave zero unique matches against 6,056 at the nominal offset.
- I also reversed the devices. I found 46/2,322 versus 12/7,176, with a lower limit of +1.76 points.
  These are overlapping observations.

I counted 31,985 unique A marks. I excluded 2,384 outside the overlap, 12 near the end and 10,519 with insufficient regular history.
I abstained on 9,634 intermediate or extreme intervals.
B had 261,046 marks. In reverse I excluded 163,094, 18 and 78,657 in those categories and abstained on 9,779.
No unique match lacked follow-up. Of the unknowns on A, 27 had multiple candidates, all on time. The rest had none.

## Six disagreements and a limit on clock precision

| Alignment on A triggers | Unique matches | Matches at −600 / +600 s | Both after late / on time | Difference in points |
| --- | ---: | ---: | ---: | ---: |
| Four intervals, 2 ms | 6,056 | 0 / 0 | 46 / 12 | +1.72 to +3.22 |
| Four intervals, 10 ms | 5,700 | 59 / 60 | 77 / 8 | +3.04 to +3.23 |
| [Published clock](../../experiments/two-tags-one-whale/same_whale.py), 10 ms | 9,436 | 712 / 647 | 77 / 15 | +3.05 |
| Published clock, 5 ms | 1,421 | 375 / 330 | 8 / 1 | +0.10 to +3.37 |

The wider interval match and both clock checks exceed the primary 1% limit for shifted matches.
At 5 ms the lower limit falls to −0.016 points after one hour deletion.
I would not use these checks to replace the primary result.

With the 10 ms clock I found a B return inside six of the 98 A gaps.
In three cases B had one mark inside the gap's first three seconds.
In the other three I counted 59, 78 and 97. None of the first returns fell within 10 ms of three seconds.
On-time warnings 4,250 and 5,726 also disagreed under the primary rule.
Hearing one side of these events could give a misleading impression of a pause.

## Exploratory checks after the count

**Position matters in this sample.** I compared two orders of the same interval classes.
Each interval has its own preceding five as reference.
The table gives definite joint gaps per opportunity under the primary match and the bounds with unknowns.

| Other interval | On time then late | Late then on time | Difference in points | Lowest after an hour deletion |
| --- | ---: | ---: | ---: | ---: |
| One back | 7/264 | 1/310 | +2.01 to +4.98 | +1.44 |
| Ten back | 20/733 | 1/627 | +2.57 to +4.89 | +2.06 |

The 10 ms clock gave 14 versus 2 and 34 versus 1 in the same groups.
The order comparison does not fix body motion or dive phase.

[S164F](../../SOURCES.md#s164f-double-deployments) Figure 3.8 describes the earlier release of A.
Table 3.8 lists 10.25 hours for A, but the start and end times span about 11.25 hours.
With the shorter limit I found 43/2,055 versus 12/6,370, at least +1.84 points apart.
The field assignment cannot establish attachment at each click.

## Next test

Could both lists miss the same sound?
On a separate deployment, have two reviewers mark both waveforms without the warning labels.
Include the three seconds after each warning and keep uncertain audibility separate.
A loss of the excess after review would undermine the pause interpretation.
Even a verified stop would leave the listener and meaning unknown.
