# Does one tag predict the pace on the other when clicks resume?

2026-12-23 · @alex-karo with OpenAI Codex · exploratory · before scoring

Closest is [T-775, corrected](../../theories/failed/pace-transfer.md) on the same six dates below, where following A hurt the forecast during continuous runs, but a reset at a break predicts that A's change **inside B's gap** will beat both B's history with shared depth and an equally sized update from **before** the gap on B's next five intervals.

[PR 2003](https://github.com/DenisSergeevitch/whales2human/pull/2003)
found a weak association over hunts. [T-1833](../../theories/failed/silent-beat.md)
tested the phase of the first mark back. [T-1191](../../theories/failed/coda-1191.md)
tested return to a band after one irregular interval below two seconds.
Here the first mark back sets the decision time. A common dive stage or
missing detections could make the records look alike. If the time of A's
change matters, a change from a different break should also do worse.

I saw those reports, the clock and tag warnings, the source schema, hash
and first file row. I checked the log, sources, current and failed work,
open PRs and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No scores for this rule. No new or reserved sample.

## One fold per date, both directions

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt from the Marques supplement at f35af43, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Sort each tag by sss (seconds), keep the first file row at ties.
Read z in metres. Use binary64. Add the offset to tag 2, even when
it supplies B. Use all supplied time up to these local limits, exclusive.

| Date | Tag 1 | Tag 2 | Offset s | Limits 1 / 2 in s |
| --- | --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a | sw14_119b | 1870.17 | 33410 / 31550 |
| 2015-03-02 | sw15_061b | sw15_061c | 3833.84 | 26770 / 21830 |
| 2015-03-19 | sw15_078a | sw15_078b | 1224.22 | 35540 / end |
| 2015-03-31 | sw15_090a | sw15_090b | 1449.72 | end / 32450 |
| 2018-05-20 | sw18_140a | sw18_140b | 2093.46 | end / end |
| 2021-08-03 | sw21_215a | sw21_215b | 13570.05 | end / end |

Clocks from [T-429](../next_click.py), limits 30 s before the
[reported release estimates](https://github.com/boris-timofeenko/whales2human/blob/2b90d12f63c618b9533e124f4f0fb28057d05e9e/experiments/tag-off/README.md)
where available, assuming comparable elapsed seconds. Omit April 1
(clock dispute), Norway (sonar), extra March 19 tags (clock break)
and all other deployments. Hold out each whole date in turn, including
any midnight continuation. No other view enters, including S01/S06/S19A,
S04 in May and other Azores products. Whales can recur. Fit on the
other dates only. No incomplete date labels enter.

## Decision and later checks

1. Consider every pair of consecutive B marks p,t with 6 ≤ t−p ≤ 60 s.
   This allows several A intervals and a lead inside a short interruption.
   At t require ten consecutive intervals ending at p, each in [0.25,1.5] s.
   Split them into two sets of five, older then recent. Pace means the
   natural log of the median interval in seconds. Call these b0,b1.
2. On A use the last mark u at or before p and the last v at or before
   t−2. Require ages p−u and t−2−v each ≤1.5 s. Require ten intervals
   ending at u (paces a0,a1) and five ending at v (a2), all in the
   same regular range. The mark five intervals before v must be strictly
   after p. No test on intervening A marks. Require finite depths at
   p,t,u,v and all four ≥100 m. Use no other depth screen.
3. Screen copies as in [T-1141](../../theories/current/coda-1141.md).
   On both tags in (p−20,p], form all A minus B time differences in
   [−3,3] s. Reject if a closed 0.004 s interval holds at least four
   and at least 20% of the smaller mark count. Then issue the forecast.
   Recompute features with both records cut at t. No later marks may
   change them.
4. Only for scoring, require the next five B intervals starting at t
   all in [0.25,1.5] s (so complete by t+7.5). Count too few marks,
   then irregular runs, then reject possible copies by the same screen
   on [t−3,t+10.5] on both lists. Report losses by cue sign (positive
   vs nonpositive). Missing rows never prove silence. The target y is
   the log median of those five intervals minus b1. Positive means slower.

## Comparison and decision

Fit linear ridge to y as in [T-775](../pace-transfer-plan.md), free
intercept, sum of squared errors plus 10 times the sum of squared
slopes, training means and population SDs (constant columns become zero).
B alone uses b0,b1, log(t−p), z(t), z(t)−z(p). Shared adds a0,a1,
z(v), z(v)−z(u). Add 0.10 times (a2−a1) to the shared prediction.
Also compare 0.10 times (a1−a0) instead, persistence (predict zero),
and the mean loss over all nonzero circular shifts of a2−a1 within
the same ordered pair in t order (one case keeps itself). These shifts
are retrospective controls. Also refit shared with a2−a1 as a free
predictor to check whether the fixed weight overshoots.

Average squared errors over scored breaks within date, then equally
over nonempty dates. Print each miss with the optional --cases flag
(source row of t and prediction errors for every scored break).
Require ≥10 scores on each of at least five dates, else inconclusive.
A candidate needs ≥1% lower loss than shared, strict wins over B alone,
persistence, older and shifted updates, a gain over shared on ≥5 dates
and after each date deletion (refit), and a gain from the free predictor.
One percent is a practical forecast floor, as in T-775. Otherwise retire
the fixed rule. Report the exact one-sided date sign tail for gains
over shared (omit ties), descriptive only because fits overlap.
Also show the loss curve through its linear and quadratic coefficients
for any fixed weight on the same cue. If the linear term is nonnegative,
no positive weight can help on these rows.

Repeat the pipeline adding −1 and +1 s to tag 2 separately, and with
a stricter copy screen (three and 10% at both screens) at nominal time.
Require a gain over shared in all three for a candidate. Count changed
decisions by B tag and source row. These are stress tests, not certified
bounds. A and B are separate tag lists. Tag assignment does not guarantee
a wearer made a click. No waveforms, path, drift bounds, direct arrival,
masking check or continuous attachment proof. The two seconds leave
time for sound to travel but cannot establish reception. No causal claim.

Run `python3 -I experiments/restart-pace/score.py ../clall.txt` from
the root. Independently reconstruct the scored counts before reporting.
Next test needs simultaneous audio and movement on new dates, with
gaps verified on B and A's clicks localized at B before the restart.
