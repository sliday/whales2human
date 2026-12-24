# Does acceleration give a whale away before it starts clicking?

T02 · [#1820](https://github.com/DenisSergeevitch/whales2human/pull/1820) · @ormeilu with OpenAI Codex · 23 December 2026 · exploratory

**Removing the last 0.3 s left two thirds of the timing gain.** A trace confined to the last sample cannot explain all of it on the published clock. But when the busiest day was removed, just under half remained. And in 192 nearby pairs, acceleration rose more before the wearer's own start than before another voice exactly **96 times**. The second comparison was added after the forecast. We cannot identify the rise as preparation to call.

[Plan](../../experiments/click-edge/plan.md) · [First commit](https://github.com/ormeilu/whales2human/commit/41d7f3fb89c9174c8bba8af576d1dc0d09332f17) · [Replay](../../experiments/README.md#acceleration-at-the-first-click)

## What is left when we stop reading the tag earlier?

After a marked coda from the wearer B, several waits on that tag have lasted equally long. Which ends now with another B start? Fit on other dates. Give the model recent call counts, the previous duration and rhythm projections. Then add two numbers from the tag, the log mean size of successive acceleration changes in each of two consecutive seconds. Gain is the increase in log probability assigned to the actual return, in nats. These comparisons condition on recorded waits. They give no alarm rate.

On the same 860 returns and 98,058 candidate places as [#1810](https://github.com/ormeilu/whales2human/blob/7f838bb211b5fee6f4bbb7f73576ed59fa1d696a/theories/failed/earlier-state.md), the full sensor model reproduced +.097307 just before the return and +.000366 with a 1.5 s gap. Depth and pitch without acceleration added only +.001144 at the edge. The baseline averaged −3.931465. With acceleration alone added, gain fell gradually as we moved both windows earlier.

| Stop reading before the mark | 0 s | .1 s | .2 s | .3 s | .5 s | 1 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gain per return | .10663 | .09332 | .08297 | .07086 | .04544 | −.00094 |
| Equal weight per date | .09905 | .05811 | .03346 | .00876 | −.01112 | .00331 |

All final samples are strictly earlier on the file clock. The gap moves the measurement, leaving the decision and acoustic history fixed. It does **not** make this a forecast issued .3 seconds ahead.

| Refit | Returns / candidates | Immediate | .3 s gap | Positive dates at .3 s | .3 s gain omitting one scored date |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 860 / 98,058 | .10663 | .07086 | 8/13 | .05276 to .07697 |
| Include outside starts in last second in both models | 860 / 98,058 | .09208 | .05873 | 8/13 | .04219 to .06455 |
| No listed click in preceding .6 s | 591 / 49,593 | .09634 | .06440 | 8/12 | .05117 to .07335 |
| Remove 2 March from fitting and scoring | 482 / 22,306 | .10005 | **.04969** | 8/12 | .03444 to .05856 |
| Entire feature clear and submerged, post hoc | 428 / 23,114 | .08078 | .05608 | 8/11 | .04457 to .06380 |

The plan required half the gain in all four planned comparisons. Without 2 March 2015 it retained 49.66%, missing by .00034 nats. **Retire that numerical prediction.** Such a small miss carries little weight about the underlying mechanism. Deletions in the last column omit scores without refitting. They measure influence, not sampling error. The single return on 29 April pulls down the equal-date result. Without March 2 the equal-date guarded gain was −.00373.

| Held date | Returns | Immediate | .3 s gap | Fully clear returns | .3 s gap there |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 46 | −.04189 | −.02274 | 25 | −.00767 |
| 2014-04-24 | 23 | −.01080 | −.09259 | 11 | .00057 |
| 2014-04-29 | 1 | −.54131 | −.73253 | 1 | −.68153 |
| 2015-03-02 | 378 | .11459 | .09394 | 141 | .05634 |
| 2015-03-19 | 46 | .18539 | .15603 | 20 | .18422 |
| 2015-03-26 | 179 | .11780 | .06029 | 121 | .04396 |
| 2015-03-31 | 57 | .02640 | −.00008 | 41 | −.01680 |
| 2015-04-01 | 4 | .41905 | .18966 | 0 | — |
| 2015-04-07 | 13 | .27963 | .14290 | 6 | .27932 |
| 2015-04-10 | 65 | .22218 | .15092 | 32 | .19852 |
| 2016-04-12 | 40 | −.04094 | −.05449 | 27 | .00513 |
| 2016-04-24 | 2 | .36790 | .05261 | 0 | — |
| 2016-05-13 | 6 | .18964 | .17001 | 3 | .14777 |

The immediate model gained on 505/860 individual returns, the guarded one on 482. In 83 cases a gain became a loss, including sw078a line 1416 (+.640 to −.560, S19A header is line 1). Of 229 returns with an outside start in the last second, **none** survived either clear screen. The clear results concern a different population and cannot establish preparation during an exchange.

## Does a click leave a trace in the last sample?

If the sensor blurs each click backwards briefly, the last sample could show a larger change when it falls very close to the click. Compare the log size of its acceleration step to that two samples earlier. Split marks into the nearer and farther halves of a native sample interval (100 or 80 ms). Average near minus far within tag, tags within date, then dates equally. Repeat two samples earlier with adjacent steps as a control. There is no interpolation across the mark. Unlike [#809](coda-809.md), we can test the timing of the final **prior** step even when the next click is close.

| Mark after >.5 s clearance¹ | Codas | Near / far clicks | Dates | Near rise | Far rise | Difference | Displaced | Omit one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B first | 691 | 341 / 350 | 11 | .106 | .055 | .051 | −.112 | −.024 to .108 |
| B later | 19 | 16 / 11 | 2 | .164 | .229 | −.065 | −.255 | −.333 to .204 |
| A first | 1,316 | 651 / 665 | 12 | .129 | .112 | .016 | −.028 | −.042 to .052 |
| A later | 30 | 27 / 26 | 3 | .178 | .076 | .102 | .016 | .010 to .220 |

¹ Exclude even a click exactly .5 s earlier. A means any local outside label. Require three clicks per half per tag and class. Rows can share codas. Only sw114b and sw103a supplied clean later B comparisons. Even unanimous independent date signs there would occur one way in four under fair signs. The later classes cannot test a common imprint reliably.

* B first missed the .10 target and was positive on 5/11 dates. Omitting 1 April reversed it. Removing tags flagged for possible slippage gave −.064 on 353 B first clicks and +.063 on 422 A first clicks. One step earlier or later in the numerator gave +.072 or +.049 for B first and +.082 or −.063 for A first. The later step can contain the event itself.
* Allow earlier neighboring marks and the contrast is +.005 for B first (992 clicks), −.006 for B later (4,752), −.014 for A first (1,937) and −.006 for A later (8,709). This improves coverage at the cost of mixing nearby clicks.
* Of 3,452 rows on contributing tags, 324 failed role, duplicate or completeness/count rules. Of 17,729 clicks in the rest, 710 failed wear or the [sw106a precaution](../current/cold-head.md), 605 depth or sample checks and 13 tied another mark. The preceding-mark screen removed 14,270 of 16,401. Of 2,131 left, 44 missed phase support.

## Does the guarded rise distinguish B from A?

[Post hoc plan before matching](https://github.com/ormeilu/whales2human/commit/8415d563449941011af7c974bef4ddc027b1baa7). The .6 s screen leaves earlier marks in the feature. We required the preceding 2.4 s free of listed clicks and the sampled interval at least 1 m deep. The forecast still gained on average (last row above). Separately take first clicks from the phase study before the minimum per half. Of 537 B and 949 A starts passing the whole-window screen, pair 192 of each without reuse on the same tag within five minutes and 5 m depth. Compare the last second's log mean step minus the preceding second's.

| Reading ends | B rise | A rise | B larger | Mean B minus A | Equal-date difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| .3 s before | .08053 | .07642 | 96/192 | .00411 | −.00271 |
| Just before | .18571 | .16272 | 97/192 | .02299 | .06771 |
| .3 s before, without 2 March | .08092 | .13357 | 63/135 | −.05265 | −.01555 |
| Just before, without 2 March | .21108 | .22611 | 67/135 | −.01503 | .06359 |

Flipping signs of whole dates gave absolute guarded differences at least as large in 3,952/4,096 assignments. Four dates had one pair each. Dates can share animals. This cannot establish equality. On sw078a the guarded rise favored B at 1303 vs 1304 (+.835 vs −.704), A at 1416 vs 1415 (−1.064 vs +1.082). Matching cannot remove shared activity, mistaken roles or selective annotation.

## Evidence boundary

The [#760](hydrotime.md) timing effect, [#807](coda-807.md) mixed role contrasts and [#1493](../current/woken.md) rise near calls can coexist. Acceleration helps locate a marked return even after removing a few samples. Neither a distinctive physical precursor nor a common short vibration has been isolated. There is no bound here on filter support, offset or drift between the processed trace and audio. Missing clicks and a gradual change shared by both whales remain possible.

The [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) labels and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dates reuse Gero and the Dominica Sperm Whale Project's recordings. [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) supplies the sensor series and [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) estimated wear bounds. Of 3,933 source rows, 457 were flagged for possible duplicate credit. There were 1,002 waits, 43 censored. Of 959 returns, 99 lacked a usable comparison after clock, wear and rival checks. The two clear fits lose another 269 and 432 respectively. All dates are reused. The support screen operates retrospectively. Neither intact attachment, direct arrivals, caller identity, hearing nor a response is established.

OpenAI Codex designed and ran both calculations. A separate Decimal reader and BFGS fits matched candidate counts and both acceleration gains per event within 1e−7 nats across all four populations. The second reader also matched all 16,401 phase assignments and step profiles and all 192 pairs. This checks computation on the same recordings.

Next, intersect sw061b starts with the [existing WhAM placements](../current/annotation-coverage.md#what-the-audio-checks) and inspect covered pre-click audio blind to acceleration for unlisted earlier pulses. A verified earlier train would challenge cleanliness in that case. Short or uncertain clips cannot certify a quiet window. Settling temporal order requires a measured audio-to-motion clock and filter response or raw synchronized traces.
