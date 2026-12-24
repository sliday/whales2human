# T-1889 · Movement peaked in 22 of 54 double click intervals against 16 matched controls

[#1889](https://github.com/DenisSergeevitch/whales2human/pull/1889) · [First plan commit](https://github.com/weals-theater/whales2human/blob/a0868ec627491dbabfb6f0dc458a2d2a3883069d/experiments/double-jolt/plan.md)

**Movement peaked in 22 of 54 doubles versus 16 controls. The excess was 26.1 points with equal groups and 11.1 points with equal pairs, but the largest date went the other way.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/double-jolt/plan.md) · [related work #832](https://github.com/DenisSergeevitch/whales2human/pull/832) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

**An exploratory lead about timing.** An abrupt movement near the
expected beat might obscure a click. It could also accompany a genuine
pause, prey pursuit or a change in direction. This test uses marked
intervals only. A missing mark cannot establish a missed sound.

Take every gap surrounded by six steady gaps on its tag. A gap
near twice the surrounding median supplies a candidate. Match it
with a nearby ordinary gap at similar depth and pace. At each
midpoint compare the largest of three successive changes of
tag-frame acceleration with the same statistic a second earlier
and later. A peak must beat both. Apply the [091a timing
correction](../failed/next-click.md#a-clock-that-is-11-seconds-off)
before reading the sensor.

The 512,475 marks had no duplicate times within tag. There were
512,454 candidate intervals. Remove 126 at the edges, 222,618 with
ineligible surrounding intervals, 29,722 outside the two ratio bands,
946 outside the sensor bounds and one crossing the clock step.
There were 57 doubles and 258,984 potential controls. Three doubles
could not be matched. The 54 pairs covered 11 dates in nine groups.

With equal group weights the two peak rates were 45.74% and 19.63%,
above the five-point margin. Moving the test three seconds earlier
gave 26.67% and 22.31%, or 15 and 17 peaks by raw count. Omitting
one group left an excess of 16.88 to 31.25 points. The 1 April
group member alone went the other way with 3 of 10 versus 6 of 10.
On 106b, count central gaps from one after sorting unique times.
Gap 2398 had a peak where its control 2380 did not. Gap 20983
had none against a peak for 21002.

### Added after inspecting the sparse dates

Two dates have only two pairs and each gives a full one-point
difference on the 0–1 scale. Retain only dates with at least five
pairs and the grouped excess falls to **9 points in five groups**.
Under the working assumption of exchangeable signs within entire
groups, 32 of 512 joint sign reversals match or exceed the original
mean. The pairs were observational, so the sign reversal is a sensitivity check.
Control and candidate durations differ by construction, which may
place normal clicks at different distances from the comparison bins.
The threshold passed, but masking remains unverified.

## By recording date

| Date | Pairs | Double | Normal | Difference | Earlier difference |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 8 | 0.3750 | 0.3750 | 0.0000 | 0.1250 |
| 2014-04-24 | 6 | 0.3333 | 0.3333 | 0.0000 | -0.1667 |
| 2014-04-29 | 3 | 0.3333 | 0.3333 | 0.0000 | 0.3333 |
| 2015-03-02 | 4 | 0.5000 | 0.0000 | 0.5000 | 0.0000 |
| 2015-03-19 | 5 | 0.6000 | 0.2000 | 0.4000 | 0.4000 |
| 2015-03-26 | 2 | 1.0000 | 0.0000 | 1.0000 | 0.0000 |
| 2015-03-31 | 8 | 0.2500 | 0.2500 | 0.0000 | 0.0000 |
| 2015-04-01 | 10 | 0.3000 | 0.6000 | -0.3000 | -0.4000 |
| 2015-04-07 | 2 | 1.0000 | 0.0000 | 1.0000 | 0.0000 |
| 2015-04-10 | 5 | 0.4000 | 0.2000 | 0.2000 | -0.2000 |
| 2016-05-12 | 1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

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
- `S429C/clall.txt`

Use the full deployment name, for example `S06/sw14_106aprh10.mat`.
All scripts check input hashes including the
[attachment table](../../experiments/behaviour-labels/deployments.csv).
The plan gives every tag and the rules for skips and incomplete windows.

```sh
python3 -IB experiments/double-jolt/run.py "$D"
python3 -IB experiments/double-jolt/check.py "$D"
python3 -IB experiments/double-jolt/extra.py "$D"
```

Codex wrote the analysis and the second calculation. A second search rebuilt the seven-gap windows, matched controls independently and checked peak tests using squared vector differences. All tag counts and date scores agreed.
Both use the same source files, attachment rules and group summaries.
The third command is the post hoc check described above.
The next test needs new evidence. Inspect synchronized audio and tag accelerations blind to the predicted missing beat.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632. Tiago A. Marques and the original tag teams, S429C supplement f35af43, no separate license identified.
No original rows or traces are included.
