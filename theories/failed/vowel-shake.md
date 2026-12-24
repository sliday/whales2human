# T-1893 · More tag motion did not identify which coda vowel labels would disagree

[#1893](https://github.com/DenisSergeevitch/whales2human/pull/1893) · [First plan commit](https://github.com/weals-theater/whales2human/blob/ac217d042f7c7aa5189cba257f7152cf44f09a15/experiments/vowel-shake/plan.md)

**Among 317 pairs, the human and automatic labels disagreed on 13 higher-motion and 14 lower-motion calls. The equal-group difference was −1.85 percentage points.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/vowel-shake/plan.md) · [related work #712](https://github.com/DenisSergeevitch/whales2human/pull/712) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment) · [S58B](../../SOURCES.md#s58b-spectral-labels)

**Retire the proposed five-point increase.** If sensor motion
distorts the measured spectrum during a call, two ways of assigning
a vowel might disagree more often then. We held tag, human vowel,
timing type and 25 m depth band fixed, and paired consecutive
calls within each such set. Root mean squared successive differences
of the three acceleration components capture changes of tilt as well
as movement and vibration. A constant sign error cancels in this norm.

Of 1,406 focal rows on the selected tags, 14 failed the click-count
screen, one failed validity and 109 had competing credits. A further
53 failed the label join or focal check, 347 lacked two binary labels,
seven failed duration and seven fell outside the usable sensor span.
The 868 remaining rows lost 132 singletons and 51 pairs through
separation or overlap. No motion ties remained.

Across 11 dates in nine groups the higher-motion call disagreed in
5.60% and its partner in 7.45% with equal group weights. Ranking
motion five seconds earlier instead gave a difference of −2.04
points. The main difference ranged from −2.19 to +0.003 points
after deleting one group. The largest date, 2 March, had 115 pairs,
with only three versus two disagreements. On 12 May just six pairs
gave one versus two.

Counting the S19A header as line 1, 061b lines 131 and 132 disagree
only on the higher-motion member, 090a lines 2128 and 2131 only
on the lower. We cannot judge either label's accuracy. Losing 347
unclassifiable rows can hide motion effects on whether a label is
assigned at all. Repeated same-tag observations share filtering and
conditions, and no hearing or response was measured.

## By recording date

| Date | Pairs | Higher motion | Lower motion | Difference | Earlier difference |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 7 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2014-04-24 | 11 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2014-04-29 | 5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2015-03-02 | 115 | 0.0261 | 0.0174 | 0.0087 | -0.0087 |
| 2015-03-19 | 24 | 0.2500 | 0.2500 | 0.0000 | 0.0000 |
| 2015-03-26 | 57 | 0.0175 | 0.0175 | 0.0000 | 0.0000 |
| 2015-03-31 | 59 | 0.0000 | 0.0169 | -0.0169 | -0.0169 |
| 2015-04-01 | 23 | 0.0870 | 0.0870 | 0.0000 | 0.0000 |
| 2015-04-07 | 4 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2015-04-10 | 6 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2016-05-12 | 6 | 0.1667 | 0.3333 | -0.1667 | -0.1667 |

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
- `S58B/codamd.csv` and `S58B/codasp.csv`

Use the full deployment name, for example `S06/sw14_106aprh10.mat`.
All scripts check input hashes including the
[attachment table](../../experiments/behaviour-labels/deployments.csv).
The plan gives every tag and the rules for skips and incomplete windows.

```sh
python3 -IB experiments/vowel-shake/run.py "$D"
python3 -IB experiments/vowel-shake/check.py "$D"
```

Codex wrote the analysis and the second calculation. Sorting each pair by movement and tabulating discordances separately reproduced both signed contrasts.
Both use the same source files, attachment rules and group summaries.

The next test needs new evidence. Have blind observers independently label paired raw recordings with measured signal-to-noise ratios.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632. Assayag et al., S19A reannotation aab40e2, no separate dataset license identified. Beguš et al., S58B spectral labels be751b8, no separate dataset license identified.
No original rows or traces are included.
