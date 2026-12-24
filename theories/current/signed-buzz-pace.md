# Does a companion's change in feeding pace predict the next buzz?

**Inconclusive.** The frozen screen yielded 24 forecasts with 9 new buzz
starts. No same-stage block had the four rows needed for the planned
control. On the reported clocks, the pace update slightly increased
the descriptive forecast loss over the joint history.

T01 · @SeiOkami with OpenAI Codex · 2026-12-23 ·
[PR #2275](https://github.com/DenisSergeevitch/whales2human/pull/2275) ·
[frozen plan](../../experiments/signed-buzz-pace/plan.md) ·
[replay](../../experiments/README.md#signed-buzz-pace).

At a minute boundary 30 to under 90 seconds after A's latest marked
buzz, forecast whether B starts a buzz in the next 90 seconds. Use the
first eligible issue per B waiting interval and direction. The joint
history sees both wearers' recent waits, starts, depth, depth change,
stroking and deep-baseline duration. The update raises the odds when
A's latest gap was shorter than its earlier median and lowers them when
it was longer. The control reassigns pace changes within the same
direction, deep-baseline runs and 30-minute block.

| Encounter | B starts / forecasts | Shorter / longer A waits | Joint history | Add pace change | Nats saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199, 18–19 July 2005 | 8/19 | 12/7 | .716686 | .691335 | +.025351 |
| 182, 1–2 July 2017 | 0/2 | 2/0 | .225754 | .254976 | −.029223 |
| 186, 5–6 July 2017 | 1/3 | 3/0 | .304523 | .301042 | +.003481 |
| Equal encounter weights | 9/24 | 17/7 | .415654 | .415785 | −.000130 |

The update hurt 14 forecasts and helped 10. Both directions in 182 lost.
The 199a/199c pair gained in both directions. The gain was +.200664 on
199a→199c (three forecasts, three starts) and +.026263 on 199c→199a
(two forecasts, zero starts). The other two reciprocal pairs in 199 and
the pair in 186 each gained in one direction and lost in the other.
The strongest loss was −.113897 on 199b→199c, five forecasts with two
starts. The +.025351 gain for encounter 199 is against a weak joint-history
model. It estimated 15 feature coefficients from five forecasts with one start
from the two 2017 encounters. The descriptive three-group sign-flip
tail was 5/8. [Review recount](https://github.com/DenisSergeevitch/whales2human/pull/2275#pullrequestreview-6489263899).
Omitting largest group 199 increased the update's loss relative to
history by .012871. Omitting 182 gave a gain of .014416 and omitting
186 gave a loss of .001936.

Of 10,005 directed boundaries, 9,630 failed A history or age, 330 failed
B history or age and 17 repeated a B interval in their direction. Four
of 28 selected opportunities lacked target coverage, one after a shorter
A wait and three after longer waits. The 18 nominal control buckets
contained one forecast in 13 buckets, two in four and three in one.
Even before reassigning cues, no direction reached eight forecasts of
either cue sign or eight starts. B had waited 63.9 s on average at
issues with a shorter cue and 44.8 s with a longer one. B's last gaps
averaged 76.8 s and 111.1 s respectively.

| Shift of A relative to B | Starts / all forecasts | Full gain | Gain on 15 common keys | Changes in A history / issue time / outcome |
| --- | ---: | ---: | ---: | ---: |
| −15 s | 10/24 | +.014162 | −.018654 | 1 / 15 / 0 |
| 0 s | 9/24 | −.000130 | −.019583 | 0 / 0 / 0 |
| +15 s | 11/24 | −.028849 | −.040067 | 2 / 15 / 2 |

No shifted common panel had reassignable cues. Prefix reconstruction
after hiding later marks reproduced the selected nominal histories and
features. A separate implementation rebuilt the source cases, labels,
features, losses and control availability. The first run named a
largest control group when all control counts were zero. The runner
now reports that field as undefined. The rerun reproduced the same
cases, scores and verdict. The replay generates all misses locally.

[S101B](../../SOURCES.md#s101b-buzz-tables) supplies wearer starts.
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) supplies
exposure, movement, annotation coverage and recording origins. Both
are reused, including in [T-127](../failed/search-time.md). Both
directions and all tags stay within their physical encounter.
[T-401](../failed/norway-pair-separation.md) reports S299R model-estimated
separations of about 5–23 km for 182a/b and 40–54 km for 186a/b at
matched vocal onsets during Baseline. These ranges weaken the case
for treating the 2017 tags as pairs that could hear each other's
feeding buzzes. Direct arrivals and a shared acoustic clock remain
unverified. The comparison addresses annotated timing. The next test
needs new paired hunts with synchronized audio, verified received starts
and enough repeated same-stage opportunities.
