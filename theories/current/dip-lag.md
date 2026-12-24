# T-1888 · Magnetic dip was most stable at the recorded alignment on all 21 tags

[#1888](https://github.com/DenisSergeevitch/whales2human/pull/1888) · [First plan commit](https://github.com/weals-theater/whales2human/blob/3532cbadb49aaa90edc9f20adf1d755a0084b33f/experiments/dip-lag/plan.md)

**The recorded alignment won on 21 of 21 tags. Typical magnetic dip deviations were 0.566° at zero lag, 0.627° one sample earlier and 0.636° one sample later.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/dip-lag/plan.md) · [related work #1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) · [S06](../../SOURCES.md#s06-depth-and-posture)

**Keep the original alignment for this panel.** A time mismatch
between acceleration and magnetic readings could create false turns
around acoustic events. We tested short shifts after correcting the
axis signs identified in [#1613](../../discoveries/compass-repair.md).
This is a sensor check. It gives no timing reference for audio.

Use complete file minutes. Of 12,284, the attachment and skip rules
retained 9,381. Requiring valid vectors and depth at least 100 m
throughout left 5,868. Every tag had at least 45 such minutes.
For each minute take the median absolute deviation of magnetic dip
around its own median, then the median deviation over minutes per tag.
A positive lag pairs the same acceleration vector with a later magnetic
vector. Smaller values mean steadier dip. On 106b, 114b and 119b
reverse the first magnetic component before doing this.

**All 21 tags beat both one-sample shifts and both five-sample
shifts.** This exceeds the 80% requirement across 11 groups and every
group omission. The zero-shift grouped mean ranged from 0.530° to
0.584° after deletions. The wider displacements, ±0.5 s, gave 1.387°
earlier and 1.363° later overall. The table averages tag medians by date.

A near tie matters. On 115b the recorded deviation was 0.928° and
advancing the magnetic lookup to an earlier point gave 0.948°.
On sign-corrected 119b the values at −1, 0, +1 were 0.526°, 0.443°,
0.485°. Neither result excludes smaller timing errors. A shared delay
in both channels, dynamic acceleration, filters and tag placement can
survive this check. No conclusion about left versus right follows,
and these are deep windows only.

## By recording date

| Date | Tags | −5 | −1 | Recorded | +1 | +5 |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 2 | 1.3524 | 0.5942 | 0.4871 | 0.5868 | 1.3463 |
| 2014-04-24 | 2 | 1.2193 | 0.4525 | 0.3830 | 0.4344 | 1.1543 |
| 2014-04-29 | 2 | 1.2992 | 0.5366 | 0.4599 | 0.5109 | 1.2114 |
| 2015-03-02 | 1 | 1.2874 | 0.5045 | 0.4566 | 0.5348 | 1.3064 |
| 2015-03-19 | 3 | 1.4261 | 0.6322 | 0.5609 | 0.6558 | 1.4378 |
| 2015-03-26 | 1 | 1.5647 | 0.7918 | 0.7429 | 0.8108 | 1.5327 |
| 2015-03-31 | 2 | 1.5976 | 0.7371 | 0.6612 | 0.7725 | 1.5792 |
| 2015-04-01 | 2 | 1.4900 | 0.6663 | 0.5874 | 0.6409 | 1.3842 |
| 2015-04-07 | 1 | 1.1213 | 0.5100 | 0.4562 | 0.4930 | 1.0885 |
| 2015-04-10 | 2 | 1.1728 | 0.5632 | 0.5300 | 0.5674 | 1.1480 |
| 2016-04-12 | 1 | 1.3064 | 0.5745 | 0.5150 | 0.6012 | 1.3123 |
| 2016-04-24 | 1 | 1.7444 | 0.9476 | 0.9279 | 0.9736 | 1.7324 |
| 2016-05-12 | 1 | 1.3668 | 0.6282 | 0.5749 | 0.6522 | 1.3549 |

A date keeps all its tags. Average the available date results within
31 March and 1 April 2015, and within 7 and 10 April 2015. Each
remaining date counts as one group. No group was reserved. The
ranges above omit one group at a time. They describe sensitivity,
with possible repeated individuals even across groups.

## Replay from the repository root

Use Python 3.11 or newer with NumPy and SciPy (tested with 2.5.5
and 1.18.1). Set `D` to a directory outside the checkout with
the following inputs from the linked source records.

- `S06/<tag>prh10.mat` for the 21 deployments in the plan

Use the full deployment name, for example `S06/sw14_106aprh10.mat`.
All scripts check input hashes including the
[attachment table](../../experiments/behaviour-labels/deployments.csv).
The plan gives every tag and the rules for skips and incomplete windows.

```sh
python3 -IB experiments/dip-lag/run.py "$D"
python3 -IB experiments/dip-lag/check.py "$D"
```

Codex wrote the analysis and the second calculation. A separate cross-product and arctangent calculation reproduced all five median deviations to seven decimals on every tag.
Both use the same source files, attachment rules and group summaries.

The next test needs new evidence. Check the timing and filter delays in the original data logger against independent synchronization pulses.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632.
No original rows or traces are included.
