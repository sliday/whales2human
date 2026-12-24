# T-1891 · A shortening opening raised error for the next four seconds of movement on every date

[#1891](https://github.com/DenisSergeevitch/whales2human/pull/1891) · [First plan commit](https://github.com/weals-theater/whales2human/blob/67e748f7bb7cc367e64cbcdfe391fab7f4576120/experiments/motion-axis/plan.md)

**Across 296 matched pairs, predicting a 0.05 increase in concentration raised mean squared error from 0.02883 to 0.03312. All 11 dates favored zero change in the contrast.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/motion-axis/plan.md) · [related work #429](https://github.com/DenisSergeevitch/whales2human/pull/429) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment)

**Retire the predicted increase.** An orienting movement might make
successive acceleration changes point mostly along a single axis.
For a window of 40 samples the score is the share of squared
three-axis differences captured by the best single line through
zero. It is invariant to a fixed rotation or axis flip. A displaced
tag, changing gravity projection or vibration can still affect it.

At the third mark compare an outside label's shorter second gap with
an equal or longer second gap. Match within tag on elapsed time,
depth, two-gap span, prior movement energy and concentration. Measure
the change from the four-second history ending one second before the
decision to the next four seconds and subtract the matched control's
change. The zero forecast gives equal changes after matching.
The +0.05 forecast expects extra concentration after a shortening.
These are paired forecasts on retrospectively selected calls, where
the catalogue already requires at least four marks. This cannot
establish a live detector at click three. No later timing enters the
cue or matching distance.

Of 2,328 outside labels, 43 failed count, 12 failed validity, 22 had
long openings and 32 lacked usable windows. There were 1,478 cues
and 741 controls. Matching used 296 of each, leaving 1,182 cues
and 445 controls. The update beat zero on 132 pairs. Mean change
difference was −0.01791 against +0.01107 for the earlier comparison.
The loss saving was −0.00429, and −0.00471 to −0.00361 on deleting
one of ten groups. The largest date accounts for 142 pairs.
Window reuse across different pairs is possible.

In S19A with the header counted as line 1, 106a lines 3232 and
3238 yielded +0.1104, favoring the cue. Lines 3256 and 3252 gave
−0.2153, favoring zero. The annotation cannot exclude another
source, an echo or an ongoing movement. These scores describe the
wearer's recorded motion, without verifying who heard the sound.

## By recording date

| Date | Pairs | Future contrast | Earlier contrast | Zero loss | Cue loss |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 11 | -0.0104 | -0.0130 | 0.0334 | 0.0369 |
| 2014-04-24 | 2 | -0.0303 | -0.0785 | 0.0024 | 0.0079 |
| 2014-04-29 | 11 | 0.0071 | 0.0712 | 0.0352 | 0.0370 |
| 2015-03-02 | 142 | -0.0016 | -0.0038 | 0.0448 | 0.0475 |
| 2015-03-19 | 21 | 0.0162 | 0.0183 | 0.0249 | 0.0258 |
| 2015-03-26 | 22 | -0.0398 | 0.0076 | 0.0322 | 0.0386 |
| 2015-03-31 | 57 | -0.0209 | -0.0331 | 0.0255 | 0.0301 |
| 2015-04-01 | 5 | -0.1176 | 0.0878 | 0.0507 | 0.0649 |
| 2015-04-10 | 10 | -0.0791 | 0.0441 | 0.0445 | 0.0549 |
| 2016-04-12 | 6 | 0.0077 | 0.0883 | 0.0194 | 0.0211 |
| 2016-04-24 | 9 | 0.0202 | -0.0509 | 0.0134 | 0.0139 |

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
python3 -IB experiments/motion-axis/run.py "$D"
python3 -IB experiments/motion-axis/check.py "$D"
```

Codex wrote the analysis and the second calculation. A singular-value calculation reproduced the energy ratios, paired score summaries and examples at printed precision.
Both use the same source files, attachment rules and group summaries.

The next test needs new evidence. Run the fixed test with authenticated external callers, continuous acoustic coverage and independent video of body movement.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632. Assayag et al., S19A reannotation aab40e2, no separate dataset license identified.
No original rows or traces are included.
