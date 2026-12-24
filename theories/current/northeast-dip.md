# T-1903 · Recorded alignment gave steadier dip on seven of eight Pacific dates

[#1903](https://github.com/DenisSergeevitch/whales2human/pull/1903) · [First plan commit](https://github.com/weals-theater/whales2human/blob/4efe3bd75965fac0752e5db146eda546d37acf39/experiments/northeast-dip/plan.md)

**In the northeast Pacific killer whale tags, zero lag beat both 0.1 s shifts on 7/8 dates at ≥5 m and both 0.5 s shifts on 8/8. Only one date qualified under the original ≥100 m rule.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/northeast-dip/plan.md) · [#1888](https://github.com/DenisSergeevitch/whales2human/pull/1888) · [S1850K](../../SOURCES.md#s1850k-killer-whale-tags) · [S06](../../SOURCES.md#s06-depth-and-posture)

The recorded alignment gave the steadiest magnetic dip on all 21
Dominica sperm whale tags in #1888. A timing mismatch between the
accelerometer and magnetometer could look like a turn. This is a
test of the two channels on a different species and in a different
ocean. The eight dates are independent of #1888. They appeared in
[#1850](../current/orca-side.md) and were selected for download size
and date separation, so their results may poorly represent long
deployments. Individual identities are unavailable. One tag per
date gives one vote regardless of duration.

## Two depth rules

All eight files passed the published hashes. Of 830 complete minutes,
816 passed the edge and sensor checks. Only 37 minutes stayed at
least 100 m deep. Requiring ten such minutes per date left 12 on
one tag, oo11_244b. The median deviations in degrees at −0.5, −0.1,
0, +0.1 and +0.5 s were 1.653, 0.821, **0.721**, 0.909 and 1.842.
The deep comparison is inconclusive under the six-date minimum.

The separate ≥5 m rule required just one submerged minute per date.
It kept 170 minutes on all eight dates. Positive lags take a later
magnetic sample. Each cell is the date median of minute median
absolute deviations in degrees. The two minute columns count the
windows passing each depth rule before applying its minimum duration.

| Date | Tag suffix | ≥100 m | ≥5 m | −0.5 s | −0.1 s | Recorded | +0.1 s | +0.5 s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2009-08-25 | 237c | 0 | 18 | 3.624 | 1.410 | 1.081 | 1.498 | 3.859 |
| 2009-09-02 | 245b | 4 | 30 | 1.816 | 1.051 | 1.004 | 1.096 | 2.118 |
| 2010-09-18 | 261a | 8 | 20 | 2.251 | 1.300 | 1.283 | 1.321 | 2.449 |
| 2010-09-22 | 265a | 4 | 38 | 4.205 | 2.222 | 1.819 | 2.049 | 4.679 |
| 2011-08-12 | 224b | 0 | 5 | 1.695 | 0.919 | 0.939 | 0.896 | 2.276 |
| 2011-09-01 | 244b | 12 | 26 | 1.211 | 0.659 | 0.633 | 0.679 | 1.106 |
| 2011-09-05 | 248a | 0 | 13 | 1.538 | 0.622 | 0.576 | 0.678 | 1.635 |
| 2014-09-21 | 264m | 9 | 20 | 2.773 | 1.637 | 1.611 | 1.808 | 2.814 |

At ≥5 m the across-date medians at zero and ±0.1 s were 1.043°,
1.176° earlier and 1.209° later. Zero beat both small shifts on
87.5% of dates, ranging from 6/7 to 7/7 after each date deletion.
It beat both larger shifts on all dates. This passes the planned
80% requirement and the comparison to the larger shifts.
Both small shifts improved on zero for oo11_224b. This date
contributed just five minutes, and the result alone cannot justify
retiming either channel.

We kept every fifth native 50 Hz sample, used the central 590
accelerations per minute, and shifted the magnetic lookup within
that minute. Dip is the arcsine of the dot product of normalized
vectors. Acceleration due to motion, shared filtering, aliasing
from decimation and near-surface movements can affect this score.
Neither a steady dip nor its time course independently dates audio.
The original ≥100 m comparison still needs at least six separate
dates with long deep dives. Synchronization pulses would distinguish
sensor timing from these other effects.

## A neighboring sperm whale date

On 13 May 2016, sw16_134a supplied 436 full minutes, 218 within the
attachment and validity limits and 172 at ≥100 m. At its native
12.5 Hz, the deviations at −400, −80, 0, +80 and +400 ms were
1.338, 0.910, **0.877**, 0.934 and 1.340 degrees. This is a
sensitivity check only. The parent panel included sw16_133a on the neighboring date.
We used the [same attachment table](../../experiments/behaviour-labels/deployments.csv).
Sw16_133b shares that date and has an unreliable magnetometer
per [#1613](../../discoveries/compass-repair.md). Neither adds
an independent encounter.

## Replay from the repository root

Use Python 3.11 or newer with NumPy and SciPy, tested with 2.5.5
and 1.18.1. Set `D` outside the checkout. Place the eight listed
[Zenodo files](https://zenodo.org/records/13308835) in
`$D/S1850K/` and [the Mendeley file](https://doi.org/10.17632/msvscjgtfp.2)
in `$D/S06/`. The hashes in the scanner come from the
[Pacific list](../../experiments/orca-side/inputs.sha256) and
[S06 list](../../experiments/inputs.sha256).

```sh
for tag in 09_237c 09_245b 10_261a 10_265a 11_224b 11_244b 11_248a 14_264m
do
  f="oo${tag}prh50.mat"
  python3 -IB experiments/northeast-dip/run.py "$f" "$D/S1850K/$f"
done | python3 -IB experiments/northeast-dip/extra.py
python3 -IB experiments/northeast-dip/run.py sw16_134aprh13.mat "$D/S06/sw16_134aprh13.mat"
```

Codex wrote and ran the scanner and the separate angle calculation
in `check.py`, which runs automatically on the same bytes. For all
850 Pacific and 860 neighboring minute-by-lag scores, cross products
and arctangents matched the normalized dot product and arcsine to
within 0.00000001°. This checks the computation, with shared eligibility
rules and input files. Expect 8 dates, 170 submerged minutes and no
missing file messages. The adjacent result is reported separately.

Jennifer Beissinger Tennessen, Marla Holt and Brianna Wright,
[S1850K](../../SOURCES.md#s1850k-killer-whale-tags), Zenodo 13308835
(2024), CC BY 4.0. Ellen Jacobs and colleagues, Dominica Sperm Whale
Project, [S06](../../SOURCES.md#s06-depth-and-posture) v2 (2024),
CC BY 4.0. Attachment estimates by @yesetsissenov in #1632.
Only derived scores are shared.
