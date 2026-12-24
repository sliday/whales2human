# Did the positions of the clicks predict a smaller turn?

[T-644](spectral-glide.md) · [#1788](https://github.com/DenisSergeevitch/whales2human/pull/1788)
· @ormeilu with Codex · 2026-12-23 · exploratory

**No improvement on these four dates.** In [#644](https://github.com/DenisSergeevitch/whales2human/pull/644)
a larger frequency difference between the two ends of a coda pointed
toward a smaller turn by the other whale in all four fits. But even
randomly placed clicks can give a large difference when they vary
widely in frequency. With that variation accounted for, only one fit
pointed toward a smaller turn. Using the positions raised forecast
error by **1.93%**. Retire this rule.

## Keep the clicks, move the ends

Take [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) rows
**2118 and 2403** on March 31 (header = 1). The first tag credits
its wearer A. The second tag marks a non-wearer. On A the first two
clicks differed from the last two by **0.931 kHz** in mean spectral
center. Pick two disjoint pairs at random from the very same call and
the expected absolute difference is already **0.491 kHz**. B had
just turned 8.32°. Accounting for the positions lowered the forecast
from 4.73° to 3.85°. B turned **16.36°** over the next five seconds.

On rows **2067 and 2352** the observed contrast was smaller than
expected (0.039 vs 0.123 kHz). The forecast rose from 9.19° to 10.96°,
closer to 14.63°. Neither example has another overlapping mark.
These angles measure changes in the tag's forward axis. The direction
to A is unknown.

We fixed the [plan](https://github.com/ormeilu/whales2human/blob/f2f946d6ff587aa5bdf04900ad7e879cab39494a/experiments/spectral-order-turn-plan.md)
after seeing the parent results and before this comparison. At each
tag's own final marked click, use both tags' recent movement, depth,
local activity, call timing and average spectral center. Add the expected
contrast U over all disjoint pairs to that context. Then add G−U,
the observed contrast minus that expectation. This tests where the
contrast occurs. Reversing all clicks leaves G unchanged. Only the
caller-side spectrum enters either model.

## Error by held-out date

Each fit excludes both directions of one date. Lower mean squared
error on log(1 + degrees) is better. A win means the last column of
errors beats context plus U for that call. Slopes are per kHz of G−U
on the other dates. The same [four groups](../../tools/encounters.csv)
were used in T-644, including the spent April 2015 date.

| Date | Calls / clicks / bouts | Overlaps | Repeat B | Context + U | Add G−U | Wins | Slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 16 / 80 / 2 | 3 | .49092 | .42684 | .45154 | 8 | +.756 |
| 2015-03-19 | 8 / 46 / 3 | 5 | .77403 | .95248 | .93136 | 5 | +.380 |
| 2015-03-31 | 78 / 412 / 12 | 32 | .38730 | .40716 | .44533 | 36 | −.711 |
| 2015-04-01 | 48 / 246 / 3 | 12 | .53248 | .42145 | .42235 | 23 | +.445 |
| Equal dates | 150 / 784 / 20 | 52 | .54618 | .55199 | .56265 | 72 | |

Bouts follow [T-644](spectral-glide.md), splitting after gaps over
30 s between endings on the first listed tag. Repeating B's last
turn beat both forecasts overall. Only the smallest date improved.
The rule needed a 2% saving, improvement on three dates, four negative
slopes and gains over repetition and without March 31. It missed all five.

In **799 of 999** refits with positions randomized separately inside
each call, error was as low or lower. The middle 95% of these scores
ran from .53016 to .57849 (median .55520). This is a comparison with
arbitrary positions. Real click order may reflect production constraints.
Four reused dates and recurring wearers give little precision about
other encounters. The 150 calls are correlated.

| Refit | Calls | Context + U | Add G−U |
| --- | ---: | ---: | ---: |
| Omit April 29 | 134 | .64781 | .63621 |
| Omit March 19 | 142 | .48561 | .52262 |
| Omit March 31 | 72 | 2.03823 | 2.09852 |
| Omit April 1 | 102 | 1.38619 | 1.38525 |
| Exclude overlapping marks | 98 | .53264 | .55902 |
| Predict earlier motion | 150 | .48345 | .51136 |
| As-released compass | 150 | .54945 | .56063 |

Dropping April 29 or April 1 flips the average difference. Without
March 31 even bounded forecasts extrapolate poorly (repeat .59914).
The earlier window ends five seconds before the last click, before
the start of every included call. It cannot exclude a turn already
starting during a call. As a post hoc check of the ridge penalty,
using G itself alongside U also worsened error (.55887).

## What the two tags establish

The [replay](../../experiments/README.md#spectral-order-and-turning)
reproduced the released-angle parent scores (.560134 → .560552).
The main comparison applies [T-1613](../../discoveries/compass-repair.md)
to 119b. This changes A's history on that date. B was always 119a.
The repair is provisional. The two mirror solutions agree on turn size.

| Pair | Wearer candidates | Short / disputed / unlinked / name mismatch | X calling / Y calling | Last-click range on X / Y, local seconds rounded |
| --- | ---: | ---: | ---: | --- |
| 119a/b | 113 | 2 / 74 / 15 / 6 | 0 / 16 | 2896–3563 / 1026–1693 |
| 078a/c | 92 | 0 / 0 / 84 / 0 | 5 / 3 | 3189–3343 / 722–876 |
| 090a/b | 182 | 0 / 16 / 88 / 0 | 64 / 14 | 5121–33711 / 3672–32261 |
| 091a/b | 110 | 0 / 19 / 43 / 0 | 25 / 23 | 7866–15198 / 5865–13197 |

The 497 candidates come from the Dominica Sperm Whale Project
recordings retagged by [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
We checked names and durations in [Beguš et al.](../../SOURCES.md#s58b-spectral-labels)
and used [Beguš and Sprouse](../../SOURCES.md#s182c-click-spectra)
click spectra and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
movement. No further exclusions for ambiguous links, spectra, sensor
gaps or follow-up. Wearer labels and matching gaps support candidate
links. No evidence here independently locates A or establishes what B
heard. Sensor coverage inside release limits cannot certify attachment.
The largest start-offset residual was 89.8 ms. Those offsets screen
links, with no bound on drift or travel time. Reflections, clipping,
beam movement and missing calls remain possible.

Codex implemented the analysis and separately checked the exported
row pairs against the parent replay, recomputed centers and all ordered
four-click selections, rebuilt motion from local sensor samples and
refit by augmented least squares. All targets, forecasts and squared
errors agreed within 4 × 10⁻¹² and the shuffle count agreed exactly.
With links fixed, removing later marks and replacing later sensor
values left all 900 tag-history vectors unchanged across the three
analyses. Whole-record matching and processing still preclude a live
forecast. These checks reuse the same data.

**Next test.** On new synchronized pairs, localize the caller and
measure each click at both tags. Check whether the edge contrast
survives the path to B before forecasting a newly starting turn.
