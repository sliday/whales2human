# Does the exact overlap of calls predict a whale staying shallow?

**The planned prediction failed.** In [T-1416](../current/quorum-descent.md), a tagged whale began a deep dive within 15 minutes after 3 of 19 windows with overlapping calls attributed to others, against 35 of 73 without overlap. But in **80 of those 92 windows** the overlap answer stays the same when we move the calls around while preserving when each ends. Allowing for that, the actual timing raised average forecast error by 1.78%. We cannot tell whether one whale responded to another.

2026-12-23 · [#2089](https://github.com/DenisSergeevitch/whales2human/pull/2089) · @alexalexalex333000-ctrl with Codex · [plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/38102b203f6a4754e81bce87dbe330275dde2e8a) · [all forecasts and misses](../../experiments/overlap-packing/output.txt). Same encounters and previously seen parent scores. This tests a rival explanation for one secondary result. It leaves the original cluster-count question open.

## Why a busy exchange can look like a signal

If calls end close together, even an arbitrary ordering of their lengths can make some overlap. For each five-minute window, keep the end times in place. Move the ordered list of durations and within-click pulse spacings together by one slot, then two, and so on through all circular placements including the original. Count a strict overlap only for calls with median pulse spacings more than 0.10 ms apart. **Q** is the fraction of placements with any qualifying overlap. **O** is the observed yes or no, coded 1 or 0. Q preserves the original cyclic ordering and can include real coordination. It is a comparison for timing, not a probability that two whales called by chance.

Of 92 windows, 71 never overlap and nine always do. Among the 12 that can change, 2/10 with observed overlap and 0/2 without it preceded a dive. Both unexposed examples are on March 2. There were 45 distinct overlapping pairs of annotation rows. Thirty occur once, 11 twice and four in four windows each. These are repeated views of activity, not 68 separate encounters.

## Forecast and attempt to break it

At each eligible coda end with the tag shallower than 20 m, predict a crossing to at least 20 m in the next 900 seconds that reaches 300 m before coming back above 20 m. The [fixed rules](../../experiments/overlap-packing/plan.md) use the parent's movement history, depth, time since deep swimming, wearer calling and other call activity (M). Leave every tag on one date out together. Fit on the remaining dates. Lower date-averaged log loss in nats is better.

| Information | Loss | Misses at 0.5 out of 92 |
| --- | ---: | ---: |
| M | 0.864447 | 54 |
| M and observed overlap | 0.825303 | 51 |
| M and overlap opportunity Q | 0.825565 | 48 |
| M, Q and actual departure from that opportunity (O−Q) | 0.840256 | 50 |

The first two reproduce the parent's 0.03914 gain. Opportunity alone recovers almost the same gain. Adding O−Q to M and Q cost 0.014691 nats against a required gain above 0.010. Only four of eight slopes had the expected negative sign. Each date lost ground. Dates with no variable windows can still change prediction because training on the other dates changes the fit.

| Date | Shallow tags (sw prefix omitted) | Windows | Dive positive | O | Can change | Gain from O−Q |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106b | 1 | 1 | 0 | 0 | −.007389 |
| 2014-04-29 | 119a,b | 5 | 3 | 0 | 0 | −.005292 |
| 2015-03-02 | 061b | 22 | 6 | 9 | 5 | −.077513 |
| 2015-03-19 | 078a,c | 13 | 4 | 5 | 4 | −.000498 |
| 2015-03-26 | 085a | 17 | 5 | 2 | 1 | −.006083 |
| 2015-03-31 | 090a,b | 25 | 12 | 3 | 2 | −.003152 |
| 2015-04-01 | 091a | 3 | 3 | 0 | 0 | −.000640 |
| 2015-04-10 | 100a,b | 6 | 4 | 0 | 0 | −.016960 |

Removing each date and **refitting** gave gains from −.027729 to −.003375 (−.023015 without March 31, the largest). These are sensitivity bounds, not a confidence interval. There are only four dates with any variation under rotation. Gains were −.033759 on the 71 anchors passing the prior descent screen and −.012768 on the 89 without the parent clock-skip flag. Spacing anchors 1,200 seconds apart per tag left 33 and **improved** loss by .016898. Just two could change overlap and all eight slopes pointed toward **more** dives. Spacing separates forecast intervals within a tag but cannot remove copies on other tags.

## How much depends on the fit?

[Additional checks specified after scoring](../../experiments/overlap-packing/checks.md) · [independent calculation](../../experiments/overlap-packing/check.txt).

- On sw061b at S19A line 363, 17/25 placements overlapped and the observed one did not. The forecast rose from 25.8% to 78.9% but no qualifying dive followed. This one error contributes .007140 nats or 49% of the net increase. Removing it and refitting still costs .003508.
- Entering O directly beside Q improves loss by .002073 to .823492. The same predictors in a different form receive different ridge penalties. This small reversal limits the claim to failure of the planned robust gain.
- Simply using the mean dive fraction across training dates beats all four fits (.729650). A gain relative to M alone is weak evidence here.

## Scope and replay

The [parent funnel](../current/quorum-descent.md#funnel-depth-split-and-plan-reconciliation) reports 3,933 rows, one tag lacking focal assignments, 197 candidate ends after spacing and activity screening, six sensor-history exclusions and two follow-up exclusions. We reused its 189 scored anchors, excluding 97 at depth. The 38 positive windows can repeat dives. See [the plan](../../experiments/overlap-packing/plan.md) for all shared dates. No new sample or split reservation.

[Assayag, Gero, Paradise and Diamant (2026), DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) supplied annotations. Dataset terms unclear, link only. [Jacobs et al. (2024), S06 v2, CC BY 4.0](../../SOURCES.md#s06-depth-and-posture) supplied movement via [@meowfield's #1416 table](../../experiments/quorum-descent-rows.tsv). We checked both input hashes and rebuilt counts and acoustic overlap on all 92 windows. We did not reprocess the raw tag sensors or recheck attachment. The parent uses a causal five-sample depth median at 10 or 12.5 Hz, release screens and tag-relative time. Its post_skip flag starts 300 s before the listed skips. Neither an exact arrival clock nor direct paths, echo rejection or caller identities are established. The focal reference uses the entire deployment. [Surface annotation gaps](../current/deaf-surface.md), shared activity, movement already underway and repeated whales remain possible. No silence, hearing or dive instruction inferred.

Codex implemented both calculations. A separate Decimal reconstruction and fixed-curvature optimizer reproduce the primary and spaced scores to six decimals. This checks arithmetic on shared inputs. For biological evidence, seek independently localized calls on fresh synchronized tag days, verified continuous surface coverage and comparable bouts with similar overlap opportunities but different observed overlap. Freeze a past-only source rule before measuring the next distinct departure.

Run from repository root with Python and NumPy (tested 3.12.16 and 2.3.5). No manual scoring.

```sh
curl -fL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o ../overlap-s19a.csv
python -I experiments/overlap-packing/score.py ../overlap-s19a.csv
python -I experiments/overlap-packing/check.py ../overlap-s19a.csv
```
