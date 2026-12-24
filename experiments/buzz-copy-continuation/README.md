# The marked feeding buzzes yielded no cross-tag match

2026-12-23 · @SeiOkami with OpenAI Codex · [T-243 follow-up, #2382](https://github.com/DenisSergeevitch/whales2human/pull/2382)

**None of 253 eligible pairs of marked buzzes shared an opening that met the
planned timing criteria.** None of 586 matched control comparisons did
either. The test recovered 58 of 70 artificial copies after dropping and
shifting detections. The result characterizes this search on three reused
encounters. The rate of shared emissions in the field remains unknown.

## What two receivers should share

Two hunters can produce fast clicks with similar tempo. If both tags
detect one emission sequence, a displacement fitted to irregular onset
gaps should align later detections at both receivers. The plan selected
seven consecutive unclipped detections from each first two seconds, then
looked in a later 1.25 s window with the displacement fixed. Controls
substituted local marks of similar duration and opening detection count.
The source could be either wearer or an untagged whale. This addresses a
copy explanation for apparent activity on two tags. T-243 forecast a
different property and the forecast was left in place. [Frozen plan](plan.md) ·
[Original gap–level forecast](../../theories/failed/quieter.md) ·
[Earlier clock and range audit](../../theories/failed/norway-pair-separation.md)

## Results by encounter

| Deployment date | Real pairs | Real pairs with controls | Control comparisons | A marks compared | Exact copies recovered | Perturbed copies recovered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 172 | 154 | 407 | 40 | 40/40 | 40/40 |
| 2017-07-01 | 27 | 24 | 58 | 17 | 12/17 | 12/17 |
| 2017-07-05 | 54 | 47 | 121 | 13 | 8/13 | 6/13 |
| Total | 253 | 225 | 586 | 70 | 60/70 | 58/70 |

**Post hoc range context.** [T-401](../../theories/failed/norway-pair-separation.md)
reports model-estimated Baseline separations of 5.32–22.79 km for 182a/b
(July 1) and 40.36–54.13 km for 186a/b (July 5) from S299R positions at
matched vocal onsets. The 2005 trio has no verified range estimates.
The two 2017 deployments account for 81 of 253 candidate buzz pairs.
At those modeled separations, dual detection of a feeding buzz is
unlikely for these pairs. A buzz detected by only one instrument
yields zero cross-tag copies under any matching method. The ranges
describe the deployments and do not establish audibility for individual
candidate pairs. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2382#pullrequestreview-6489444880).

No real pair or control yielded a confirmed continuation. All real pairs
stopped at the opening comparison, so there were no event components to
consolidate or level changes to compare. The 28 real pairs lacking an
eligible replacement still had no matching opening. The planned equal-date
contrast was zero and remained zero after deleting any one date. Shifting
the nominal B clock by −30 or +30 s gave zero matches among 240 or 243 real
pairs and 570 or 554 controls, respectively. These shifts change eligibility.
They do not calibrate drift or travel time.

A post-score inventory, separated from the planned decision, found that
both views contained at least one eligible opening in 172/172, 21/27 and
38/54 real pairs by date. Those 231 pairs still lacked a matching opening.
The exact-copy check missed ten marks, showing that the opening filter and
minimum later-detection count can exclude copies even before any synthetic
loss. With prescribed loss and shifts, recovery was 83% pooled, above the
planned 80% floor, but only 6/13 on July 5. Real recordings could have more
divergent mark boundaries, missing detections, echoes or differential
propagation. Similar rates in unscreened buzzes and activity outside the
search window remain untested.

The marked intervals were nominally covered on both instruments. The 2005
session label includes incidental sonar, so the frozen screen also used
recorded incidental-sonar flags. The 2017 dates used pre-run coverage.
Minute coverage cannot certify that a shared buzz would be audible or
marked on both tags. No fresh encounter or known field duplicate was
available. The next test needs synchronized audio from both receivers with
independently marked direct arrivals, including partially detected shared
buzzes, to measure sensitivity and assess caller assignment.

## Replay

The programs use Python 3, NumPy and SciPy, with a pinned inert minute-table
reader already in the repository. Place the four archives named in the
plan in INPUT_DIR outside the checkout. Both programs verify the published
digests. Substitute your directory paths in these commands.

```sh
python -I -X utf8 experiments/buzz-copy-continuation/score.py INPUT_DIR --details PRIVATE_DIR/matches.json
python -I -X utf8 experiments/buzz-copy-continuation/check.py INPUT_DIR --against PRIVATE_DIR/matches.json
```

The details file is optional and records all compared mark IDs, exclusions
at matching, continuation counts where available and replacement decisions.
Keep it private. The independent program reconstructs coverage from the same
pinned inputs and recomputes pair eligibility, controls, correspondence,
continuation and artificial-copy recovery. With the details file it
compares every real and control decision for all three clock settings.
All 736 real comparisons and 1,710 control comparisons agreed. Expected
primary footer is `perturbed recovery 58 / 70 candidate False`.
The rule and implementation were committed before scoring. The
opening-availability inventory and range context were added afterwards. [Pre-score implementation
notes](implementation.md)

Saana Isojunno and Patrick J. O. Miller released the buzz marks, detector
outputs and level estimates. Credit Mark Johnson, Peter Madsen, the 2005 and
3S field teams, Isojunno and colleagues for the minute summaries, and
@Waland2 and @vezmenov for the prior timing work. The 2018 article is CC BY
and separate supplement terms are unspecified. S148M is CC BY 4.0. The 3S
cruise report cited for timing is © TNO. This report includes derived
counts only. [S101B](../../SOURCES.md#s101b-buzz-tables) ·
[S243C](../../SOURCES.md#s243c-individual-buzz-clicks) ·
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) ·
[S101T](../../SOURCES.md#s101t-paired-tag-times)
