# T-1890 · Two surface paths fit 25 of 1,225 openings, short of the planned excess

[#1890](https://github.com/DenisSergeevitch/whales2human/pull/1890) · [First plan commit](https://github.com/weals-theater/whales2human/blob/052102be5df0f6277c21fe41a0360a330658f89e/experiments/mirror-window/plan.md)

**Both gaps fit in 25 openings versus 18.47 expected after rotating depths. With equal group weights the excess was 1.18 percentage points, below the required two.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/mirror-window/plan.md) · [related work #503](https://github.com/DenisSergeevitch/whales2human/pull/503) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment)

**Retire the prediction of a two-point excess.** A focal coda
can have four marks even if only two sound emissions are involved.
We asked whether marks two and four could be simple surface returns
of one and three. The check is geometric and cannot delete any mark.

For each possible direct arrival with measured depth p, the direct
path to a source within L metres is at most L. The reflected path
in a flat image model is at least twice the true receiver depth
minus L. Its excess path is bounded above by twice that depth
by the triangle inequality. Apply the plan's ±2 m pressure allowance,
1,450–1,550 m/s speed range and ±2 ms timing allowance to both gaps.
These bounds assume stationary endpoints and treat the measured
depth as the relevant receiver depth.

Of 1,406 focal rows on the selected tags, exclude 14 for click count,
one for validity, and 109 for competing focal credits. Exclude 27
outside the trimmed time span, 29 for shallow or invalid depth
and one without another eligible opening on its tag. This gives
1,225 openings on 19 tags, 12 dates and ten groups.

With L = 15 m, 58 fit the first gap alone or together with the
third. Both fit in 3.62% versus 2.44% after rotating paired depths
within a tag, with a gain of 0.78 to 1.63 points after deleting
one group. At L = 5 m, 37 fit the first gap, seven fit both versus
6.76 expected. The weighted gain fell to 0.12 points and ranged
from −0.11 to +0.40. Depth and rhythm can covary within a dive.
Rotating breaks that relation too.

In S19A, numbering the header as line 1, 090b line 2444 fits both
bands even at 5 m, 106b line 3384 fits both only at 15 m, and 061b
line 59 fails the second reflection even at 15 m. Other acoustic paths
and erroneous focal labels remain possible. A competing arrival
would need waveform and direction evidence.

## By recording date

| Date | Openings | Fit 15 m | Rotated | Difference | Difference 5 m |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 45 | 0.0222 | 0.0509 | -0.0287 | -0.0245 |
| 2014-04-24 | 28 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2014-04-29 | 37 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2015-03-02 | 399 | 0.0025 | 0.0079 | -0.0054 | -0.0025 |
| 2015-03-19 | 92 | 0.0000 | 0.0021 | -0.0021 | -0.0008 |
| 2015-03-26 | 199 | 0.0000 | 0.0026 | -0.0026 | -0.0013 |
| 2015-03-31 | 164 | 0.0183 | 0.0107 | 0.0075 | 0.0024 |
| 2015-04-01 | 91 | 0.0879 | 0.0499 | 0.0380 | 0.0113 |
| 2015-04-07 | 15 | 0.2000 | 0.1238 | 0.0762 | 0.0381 |
| 2015-04-10 | 77 | 0.0260 | 0.0076 | 0.0184 | -0.0022 |
| 2016-04-12 | 47 | 0.1064 | 0.0606 | 0.0458 | 0.0213 |
| 2016-05-12 | 31 | 0.0645 | 0.0237 | 0.0409 | -0.0054 |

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
- `S19A/dswp-2014-2016-retagged-maor-2025.csv`

Use the full deployment name, for example `S06/sw14_106aprh10.mat`.
All scripts check input hashes including the
[attachment table](../../experiments/behaviour-labels/deployments.csv).
The plan gives every tag and the rules for skips and incomplete windows.

```sh
python3 -IB experiments/mirror-window/run.py "$D"
python3 -IB experiments/mirror-window/check.py "$D"
```

Codex wrote the analysis and the second calculation. Solving the inequalities for receiver depth and enumerating every nonzero circular shift reproduced the fit counts and contrasts.
Both use the same source files, attachment rules and group summaries.

The next test needs new evidence. Compare direct and reflected wavefronts on a calibrated array with simultaneous tag pressure.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632. Assayag et al., S19A reannotation aab40e2, no separate dataset license identified.
No original rows or traces are included.
