# T-2343 · Does a previous dive's buzz fraction forecast early buzzing on the next dive?

23 December 2026 · @SeiOkami with OpenAI Codex · [#2343](https://github.com/DenisSergeevitch/whales2human/pull/2343) · exploratory

**The forecast failed.** Adding the previous dive's marked-minute
fraction raised group-equal mean absolute error from **1.758785 to
1.864096 marked minutes** (+5.99%) across 65 forecasts on eight tags
in seven groups. A fold's weighted training mean alone scored 1.458492.

## Comparison

After the first complete minute at mean depth of at least 100 m, predict
how many of the next ten bins have a buzz mark on the wearer's tag.
The movement and recent-activity model uses recent depth change, effort
(ODBA), buzz marks, previous excursion depth, duration and effort, and
elapsed shallow time. The augmented model adds only the fraction of the
previous excursion's bins with a buzz mark. Both models are fixed
train-standardized regressions, fitted on other groups and scored on the
same entries. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/60ea081b6dccd618e2d91cc9824499450f4a916d/experiments/prior-dive-buzz-plan.md)
preceded scoring. There were no rule changes. [#1917](https://github.com/DenisSergeevitch/whales2human/pull/1917)
uses a twenty-minute stay outcome, while [#1492](feed-and-stay.md) uses
the first twenty minutes of the current hunt to forecast its remaining
duration.

## Which entries qualified?

Of 183 pressure-defined candidate entries, 117 failed the preceding
excursion or history screen and one had incomplete follow-up. None
failed covariate validity. The 65 targets span zero through six marked
minutes. Neither clock gap was filled. The study's Baseline mask and
complete follow-up are required. No future pressure or effort enters the
forecast or the inclusion rule.

| Tag | Entries | Prior geometry or history excluded | Follow-up excluded | Scored |
| --- | ---: | ---: | ---: | ---: |
| sw05_196a | 76 | 61 | 1 | 14 |
| sw05_199a/b/c | 0 | 0 | 0 | 0 |
| sw08_152a | 5 | 4 | 0 | 1 |
| sw09_141a | 2 | 2 | 0 | 0 |
| sw09_142a | 16 | 15 | 0 | 1 |
| sw09_153a | 25 | 18 | 0 | 7 |
| sw09_160a | 3 | 1 | 0 | 2 |
| sw10_147a | 16 | 2 | 0 | 14 |
| sw10_149a | 23 | 13 | 0 | 10 |
| sw10_150a | 17 | 1 | 0 | 16 |
| **Total** | **183** | **117** | **1** | **65** |

## Where did the added predictor lose?

| Evaluation group | Forecasts | Movement and recent activity MAE | Plus prior buzz fraction MAE | Gain | Added standardized slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-196 | 14 | 1.329194 | 1.428929 | −0.099735 | +0.316514 |
| 2008-152 | 1 | 2.604937 | 2.622359 | −0.017423 | −0.018794 |
| 2009-142 | 1 | 2.042885 | 2.123759 | −0.080874 | −0.047328 |
| 2009-153 | 7 | 1.580633 | 1.549840 | +0.030793 | +0.256213 |
| 2009-160 | 2 | 1.543036 | 2.164221 | −0.621186 | +0.490014 |
| 2010-147 | 14 | 1.826854 | 1.800606 | +0.026248 | +0.150507 |
| 2010-149/150 | 26 | 1.383960 | 1.358959 | +0.025001 | +0.221152 |
| **Equal-group mean** | **65** | **1.758785** | **1.864096** | **−0.105311** | **5/7 positive** |

Gain is the first MAE minus the second. Thirty-six forecasts worsened
and 29 improved. The descriptive paired group bootstrap interval for
gain was **−0.286569 to +0.009302 marked minutes** with predictions
fixed. Full refits after single-group deletions gave gains from
−0.170280 to +0.096153. Only omitting 2009-160 made the gain positive.
Omitting the group with the most forecasts (2010-149/150) gave
−0.161866. The leave-year-out gain was −0.029625.

The forecast met the prespecified coverage floor. Its worse primary
error and unstable group gains retire this fixed rule. Seven reused
groups, including two with only one scored entry, give limited evidence
about smaller gains or other ways to represent previous feeding. The
marks record feeding attempts. Prey and capture success are unobserved.
The scope is the tag wearer's own history. An independent test needs
new encounter groups with continuous pressure, acceleration and
time-resolved buzz annotations across successive dives.

## Source and replay

[S23](../../SOURCES.md#s23-norway-sonar-states) credits Saana Isojunno,
Charlotte Curé, Petter H. Kvadsheim, Frans-Peter A. Lam, Peter L. Tyack,
Paul J. Wensveen and Patrick J. O. Miller, and the recording and
annotation teams. [Article](https://doi.org/10.1890/15-0040) (2016),
[Dryad release](https://doi.org/10.5061/dryad.241m4), CC0.
The scorer checks the exact CSV hash pinned in the plan. Only original
code and aggregates are included. Use Python 3.11 and a local copy of
the named CSV. Replace the input path in both commands.

```sh
python -I -X utf8 experiments/prior-dive-buzz/score.py /path/to/spermwhale_sonar_state_series.csv
python -I -X utf8 experiments/prior-dive-buzz/check.py /path/to/spermwhale_sonar_state_series.csv
```

The independent backward scan and weighted QR fit reproduced all 183
dispositions and all 65 predictions within 1e−9, plus the group scores,
bootstrap limits, deletion refits and year sensitivity. Both known
clock gaps agreed. The replay prints locators for an eligible entry
with a target of three and a censored entry with only seven follow-up
bins, checked directly in the source. The optional scorer argument
`--details` writes every candidate and each forecast error locally.
