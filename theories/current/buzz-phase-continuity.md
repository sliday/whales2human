# T-2513 · Short–long spacing inside rapid click runs

@SeiOkami with OpenAI Codex · [#2513](https://github.com/DenisSergeevitch/whales2human/pull/2513) · 2026-12-24

**Phase agreement exceeded the phase-flip control and fell short of the registered effect size.** Across 51,474 windows from 3,968 rapid runs on 23 deployment days, the equal-day signed agreement was **+0.03068** against **+0.00006** after flipping second-block phase by run. The 95% field-year bootstrap interval, **+0.02030 to +0.05597**, includes the registered +0.05 minimum. The exploratory verdict is unresolved.

## What was compared

Each window contains two groups of 16 gaps between detections. A separator gap keeps the click endpoints disjoint. After removing linear tempo drift within each group, the comparison asks whether even or odd gaps are longer in both groups. A match scores +1, a switch −1, and a tie zero. The independent recount found 10,928 matches, 9,269 switches and 31,277 ties before hierarchical weighting. Agreement minus disagreement is 3.07 percentage points with the registered weights. The control flips the second group's signs for whole runs, preserving the magnitudes and internal cadence in each group. None of 999 controls reached the observed score, with a corrected tail of .001. The even-lag contrast was +0.03408. Leave-one-field-year-out scores ranged from +0.02440 to +0.03461. Twenty of 23 days scored positive. The high-scoring 2008 day (+0.16894, 179 windows) contributed to the upper interval, and the 2009 day with 88 windows scored −0.03822. The commands below print every day and its counters.

The archives contain 2,064,818 detections on 28 tags. The run rule split at 14,287 gaps and excluded 10,275 insufficient runs. Edge trimming removed 78,350 marks from long runs, and the incomplete-tile rule dropped 66,210 remaining marks. Of complete tiles, eight failed the clipping or finite-level screen and 3,614 failed the gap screen. Every deployment day met the primary support floor. These are operational interiors in an export of feeding-buzz detections. We have no audited boundary match or continuous coverage between them.

## Mark errors and echoes

| Window screen | Windows | Days | Score | 95% field-year interval |
| --- | ---: | ---: | ---: | ---: |
| Primary | 51,474 | 23 | +0.03068 | +0.02030 to +0.05597 |
| Exclude isolated omission-compatible gaps | 51,187 | 23 | +0.03007 | +0.02035 to +0.05508 |
| Above-median peak level with balanced peak and exposure levels by parity | 25,591 | 22 | +0.03515 | +0.01863 to +0.07641 |

With 2,000 valid windows each, smooth drift with timestamp jitter, one omitted timestamp and one extra timestamp scored −0.0085, +0.0245 and −0.0180. The planted continuous alternation scored +1.0000. These controls cover the specific plants in the [registered plan](../../experiments/buzz-phase-continuity/plan.md). A detection process with persistent alternating errors could still make the marks align.

On 1,117 phase-matched windows from 18 days where the paired period changed by at least 15%, the shorter parity followed the changing pair period more closely than a constant delay. Equal-day absolute log error was 0.05919 for proportional timing and 0.25166 for fixed delay. Every eligible day favored the proportional model. The year-bootstrap interval for proportional minus fixed-delay error was −0.21994 to −0.17070. The periods include the short gaps, and this subset was selected for matching phase and changing period. This comparison describes how detected gaps move together. Changing echo delays could produce it too. Resolving emission phase needs stereo waveform audits that independently label clicks and echoes.

## Post hoc calibration precision

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2513#pullrequestreview-6490284314) noted that the original ±0.10 artifact tolerance was wider than the +0.05 registered effect threshold and that the omitted-timestamp mean (+0.02450) was close to the archived estimate (+0.03068). To improve Monte Carlo precision we repeated the four registered plants with 100,000 sequences per case and seed 20261224. We kept the same pace trend, jitter, mark edits, gate and phase score. Every sequence passed the gap gate.

| Artifact plant | Original mean (2,000) | Expanded mean (100,000) | Approximate 95% Monte Carlo interval |
| --- | ---: | ---: | ---: |
| Smooth drift and timestamp jitter | −0.00850 | −0.00357 | −0.00809 to +0.00095 |
| One omitted timestamp after jitter | +0.02450 | +0.00174 | −0.00349 to +0.00697 |
| One extra timestamp after jitter | −0.01800 | +0.00246 | −0.00282 to +0.00774 |

The planted alternation scored +1.00000 in all 100,000 accepted sequences. For these specific artifact plants the larger runs put the mean close to zero, well below the archived estimate. The intervals quantify simulation precision under the chosen models. They leave systematic timestamp errors, correlated omissions and persistent echo handling as alternatives in the archive. The primary score and unresolved verdict are unchanged.

```sh
python -I -X utf8 experiments/buzz-phase-continuity/calibration-precision.py
python -I -X utf8 experiments/buzz-phase-continuity/calibration-precision.py --registered-size
```

The second command reproduces the four original trial means using a separately implemented parity calculation. Neither command reads an archive.

## Reproduce

The analysis uses [S243C Data Sheets 2 and 3](../../SOURCES.md#s243c-individual-buzz-clicks) from [Isojunno and Miller (2018)](https://doi.org/10.3389/fevo.2018.00200). Credit the authors for acoustic audits, detections and levels, and Mark Johnson, Peter Madsen, the 3S crews and research teams for fieldwork and access. The article is CC BY. The supplement terms are unspecified and the original archives are linked in the source ledger. All deployments are exploratory on previously studied material. [#243](https://github.com/DenisSergeevitch/whales2human/pull/243) used the paired dates for gap and level ordering. [#2457](https://github.com/DenisSergeevitch/whales2human/pull/2457) used the same archives for omission-compatible intervals at buzz endings. No new encounter was reserved.

Use Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the repository root, substitute paths to the local archives. Both scripts check the digests. No manual labeling is required.

```sh
python -I -X utf8 experiments/buzz-phase-continuity/score.py SHEET2 SHEET3
python -I -X utf8 experiments/buzz-phase-continuity/check.py SHEET2 SHEET3
```

Expect `primary first=+0.03068324 second=+0.03407786` and `verdict=UNRESOLVED`. The independent script matched all 23 deployment counts, sign counts, phase and lag scores, and field-year interval. It uses a separate archive parser, scalar least-squares residual calculation, and day and year aggregation. The scorer's optional `--details PATH` writes local source locators for all windows, including ties and switches. Keep that file local. The [implementation notes](../../experiments/buzz-phase-continuity/decisions.md) record clarifications entered before archive scoring.
