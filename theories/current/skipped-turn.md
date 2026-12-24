# T02 · Did the next voice wait for a missed turn?

**Five of seven apparent bypasses began before the expected turn
was due.** All five had a later mark from the supposedly skipped
role within eight seconds. Those starts cannot reflect waiting for
that particular projected deadline on the recorder clock. The two
remaining cases lack a timely later mark from that role. Neither
establishes silence.

This exploratory follow-up to [#282](https://github.com/DenisSergeevitch/whales2human/pull/282)
uses the same [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
recordings. The earlier runs and some outcomes were already visible.
The [plan](../../experiments/skipped-turn-plan.md) at b2ec70c fixed the
comparison. The deadline audit at 92cb38b followed scoring.

## Two forecasts from the same clock

After A B C D A, repeat the time between the two A starts. Add it
to B's and C's previous starts. If C starts next, compare its timing
to both forecasts. If B then C start, make the same comparison as a
reference. A and C form one proposed pair, B and D the other.
Letters describe positions within each window. They are not animal IDs.

Times in ms from the second A. Lines include the CSV header.

| Date in 2015 | C line | B due | C due | C observed | Next B within 8 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 2 | 391 | 2603.2 | 2690.1 | 544.9 | 3073.4 |
| March 2 | 395 | 544.9 | 3073.4 | 425.3 | 4165.4 |
| March 2 | 426 | 340.3 | 711.8 | 65.8 | 3402.0 |
| March 2 | 757 | 1506.0 | 2577.1 | 139.2 | 328.4 |
| March 2 | 974 | 987.8 | 2819.4 | 2983.2 | — |
| March 2 | 997 | 781.5 | 1775.2 | 1354.2 | — |
| March 19 | 1381 | 2773.2 | 2785.7 | 2704.1 | 2991.1 |

At 757 both voices started before even B was due. That is the
only bypass with a later B before C's projected slot. At 974 C
was within 164 ms of its projected time. The 65.8 ms entry at 426
may have been underway when the recorder registered A.

## Error and support

| Order | Date | Cases | Mean absolute error at B (ms) | At C (ms) |
| --- | --- | ---: | ---: | ---: |
| C next | March 2 | 6 | 1064.55 | 1410.33 |
| C next | March 19 | 1 | 69.10 | 81.60 |
| B then C | March 2 | 1 | 698.00 | 296.10 |
| B then C | March 19 | 2 | 754.00 | 227.60 |

Equal-date error increased by 179.14 ms using C's slot for bypasses.
Omitting a date leaves increases of 12.50 or 345.78 ms. Dropping
line 395 alone reverses the result to a 39.13 ms reduction. Requiring
a preceding D leaves five bypasses and a 360.65 ms increase. Removing
recordings with matching role 1 copies changes nothing. On the five
bypasses with an available previous C interval, repeating C's own
period gives errors of 1720.6 ms on March 2 and 461.8 on March 19.

With ordinary order C's slot wins all three cases, by 464.15 ms
on average across dates. Selecting C as next favors early C starts
while requiring B first can favor late ones. Overlapping histories
and this selection prevent interpreting the contrast as adaptation.
The planned minimum of ten bypasses across three dates was missed.
**Inconclusive for independent conversations.**

## Coverage and replay

Seven reused development dates, one primary tag per day. Of 2,453
starts, 365 lacked four predecessors, 2,062 had another order and
three had long or tied histories. Of 23 forecasts, 11 had other
orders, two lacked timely follow-up, seven were bypasses and three
ordinary. Only two dates scored. Partial annotations, local role
assignments, echoes and propagation delay limit interpretation.
On new independently localized tracks, freeze both forecasts and
compare all returns regardless of order, with verified recording coverage.

Run `python3 -I experiments/skipped_turn.py ../sperm-whale-dialogues.csv`
on the pinned S01 file outside the checkout. Windows print history
and following lines, order, stronger-history flag and predicted
times (B, C, then own interval if available). Targets give observed
times and errors. Deadline rows give signed lead and subsequent B.
No manual assignments. A separate decimal-time forward scan matched
all 23 classifications, ten pairs of errors and subsequent B marks.
