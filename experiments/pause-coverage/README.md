# One record went quiet while another listed three codas

@Nafarion with OpenAI Codex · 23 December 2026 · Exploratory, on previously examined Dominica recordings

On 31 March 2015, five seconds passed after a marked exchange. Over the next 20 seconds the table for one tag had no coda. A second tag's table listed three. **An empty interval on the first record cannot establish silence across the group.** We cannot tell whether the first tag missed a sound, whether its annotator omitted it, or whether the whales were in different acoustic settings.

This is a check of the [surface coverage problem](../../theories/current/deaf-surface.md) at a specific point where a forecast of conversation ending could go wrong. The [archived question](plan.md) was whether overlap before a break foretells a return of both roles. That prediction failed. The investigation of coverage and movement followed. A [separate transfer plan](next-plan.md) defines the next check.

## Two receivers

We found **34** windows with a second receiver passing the pressure and timing checks. The first table showed no new coda in 12. In two of those 12 the other table listed calls. Only one survives a stricter wear check. These are examples, too few to estimate a general miss rate.

| Day | Last S19A line on first tag | Second tag and S19A lines inside the empty window | Earlier matched starts | Inside stricter wear bounds on both? |
|---|---|---|---:|---|
| 31 March 2015 | 090a, 2259 | 090b, 2547–2549 | 153 | Yes |
| 19 March 2015 | 078a, 1398 | 078c, 1492–1494 | 8 | No |

CSV headers count as line 1. Both pressure readings were shallower than 2 m at every projected start. All six marks on the other receivers were credited to a non-wearer. The observations therefore say little about the identity or location of the source. On 19 March neither tag had yet recorded a depth over 20 m. Restricting both records to the span between their first and last samples deeper than 20 m leaves 31 windows, ten empty, one with another listing. Even the stricter case lacks an independently localized caller.

We aligned the tags by agreement of click intervals, excluding the comparison itself from the clock fit. The main table had at least one recent matching call on each date. Refitting on earlier anchors alone changed the estimated lag by 0.0443 s in the first example and zero in the second. Removing one earlier pair at a time gave ranges 0.0032 s and 0.0008 s. The three starts still fell more than two seconds inside each window. Changing the offset by one second either way left both counterexamples. These checks assess the fit, without bounding clock drift or travel time. [S01](../../SOURCES.md#s01-dominica-dialogues) also lists the alternate starts (lines 2583–2585 and 1516–1518 respectively), with no corresponding listing on the main record. It reuses the same observations. The five-second break itself is defined on the first record. One of the 34 second views has a mark inside the protected part of that initial gap, changing to two or zero as the clock shifts.

## The prediction that failed

We used one tag per date. Among 3,071 distinct coda ends in the [retagged tables](../../SOURCES.md#s19a-retagged-deployment), 395 led to five seconds with no marked activity. In 207 both the wearer and another role were listed in the preceding 30 seconds. One opportunity crossed a gap in bout numbering, 12 failed coverage and 11 touched ambiguous or incomplete marks. Of the **183** retained windows on 14 dates, both role classes appeared over the next 20 seconds in 69, the wearer alone in 25, others alone in 39 and neither in 50. “Other” pools potentially different animals.

With at least 100 ms of overlap before the gap, both classes returned in 54/141 cases. Without overlap they returned in 15/42. The correction to the history forecast saved just **0.00039 nat** against a target of 0.01, and the fitted direction was negative in every fold. The correction beat 460/999 within-tag rotations. The gain ranged from −0.0194 to +0.0176 on resampling date scores. The sign reversed on the later seven dates and on the 97 disjoint windows. Only three dates had ten disjoint cases, short of the six required. Small contributions remain unresolved.

| Both roles return | Cases | Constant K | Activity and depth C | Role history H | With overlap J |
|---|---:|---:|---:|---:|---:|
| Held dates | 183 | 0.65467 | 0.66992 | 0.76996 | 0.76958 |
| Early to later | 46 | 0.63919 | 0.64087 | 0.82009 | 0.82071 |
| Disjoint | 97 | 0.71239 | 0.70339 | 0.75543 | 0.75684 |

Tables show mean natural log loss, lower is better. Each date has equal weight. The held-date models also remove training on adjacent days and on the same known wearer. Folds share training data. Estimates from date resampling are descriptive. The largest date supplied 55 windows, and one date supplied just one.

## Pressure and the chance of any further listing

An apparently useful signal is mostly immediate. A simple warning flags 32 windows if depth is already under 2 m or a straight projection of the last five seconds reaches that threshold in the following 20 seconds. **24/32** warned windows had no further mark against **26/151** others. But 26 of the 32 were already shallow. Only six warnings anticipated a crossing from deeper water, and just two of those six were followed by no mark.

| Any listed call | Cases | Constant K | Recent calls T | Warning R | Pressure M |
|---|---:|---:|---:|---:|---:|
| Held dates | 183 | 0.62732 | 0.60119 | 0.55804 | 0.45795 |
| Early to later | 46 | 0.69419 | 0.86132 | 0.66519 | 0.65728 |
| Disjoint | 97 | 0.56230 | 0.48466 | 0.52272 | 0.42827 |
| Omit largest date and refit | 128 | 0.63270 | 0.59615 | 0.56995 | 0.46580 |
| Stricter wear bounds | 163 | 0.62036 | 0.57987 | 0.54754 | 0.42301 |
| All 55 seconds at least 2 m deep | 144 | 0.62080 | 0.74955 | 0.62113 | 0.61160 |

Depth, its recent changes and the shallow indicator (M) beat K on 14/14 held dates and all 999 rotations. The advantage shrank from 0.16937 nat to 0.03691 when trained on earlier dates only (6/7 dates better, resampled range −0.027 to +0.104). It shrank to 0.00921 nat among windows that stayed at least 2 m deep (range −0.134 to +0.148). That last restriction uses future pressure and serves only as a diagnostic. Pressure may reflect both a change in behavior and a change in coverage. No sound cue is established. A decisive follow-up needs continuous matched sound, with the surface intervals annotated independently.

### How much do small dates matter?

[@YevgeniyMovsesov's recount](https://github.com/DenisSergeevitch/whales2human/pull/2044#pullrequestreview-6477992535)
prompted this [exploratory check](plan.md#2026-12-23--review-check-on-date-weights).
The **six** dates with at most three windows carry 6/14 of the
test weight in the original average. They contribute **15/183**
windows. In date order they are 2014-04-16, 2014-04-24, 2014-04-29,
2015-04-07,
2016-04-24 and 2016-05-13, with 3, 3, 1, 2, 3 and 3 windows
respectively. The largest date, 2015-03-02, supplies 55.
The first two rows use identical held-out predictions. Only their
test weights differ. Training always gives equal mass to each
eligible date. K and M predict any listing. H and J predict both
roles returning. Positive differences mean lower natural log loss.

| Evaluation | Windows | K | M | K − M | H | J | H − J |
|---|---:|---:|---:|---:|---:|---:|---:|
| Equal dates | 183 | .627318 | .457952 | +.169367 | .769964 | .769577 | +.000387 |
| Equal windows | 183 | .594064 | .454462 | +.139603 | .748847 | .744930 | +.003917 |
| Equal windows, remove largest date and refit | 128 | .604071 | .460738 | +.143333 | .748559 | .742652 | +.005907 |
| Equal windows, omit small dates at scoring only | 168 | .587115 | .452903 | +.134212 | .755705 | .750035 | +.005670 |
| Equal windows, remove small dates and refit | 168 | .591665 | .451891 | +.139773 | .632607 | .633865 | −.001258 |

The last two rows test the same 168 windows. Removing small dates
from training reverses the pooled overlap gain. Giving each of the
eight remaining dates equal test weight after that refit gives
+.002510. Both training composition and the reporting unit matter.
Omitting just one test date with fits fixed gives pooled H − J
from +.002753 to +.005275 and K − M from +.123076 to +.152743.

On all 183 windows J beats 849/999 rotations when pooled, versus
460/999 by date. Both miss the planned 976 and .01 nat gates.
The pooled constant for both roles (.670553) still beats J.
M beats 999/999 rotations either way. The pressure comparison
holds here but failed on alternate tags. A listing depends on
coverage and windows from one day can overlap.

The [second calculation](review.py) reconstructs the eligible windows
by the separate sweep in check.py, checks motion, outcomes and
overlap, and shares the history columns with run.py. BFGS fits and
a bracketed root for the overlap coefficient recover all four
losses under both weightings to eight decimal places on the full
panel. This checks arithmetic on reused encounters.

### Can a startup fault mimic an earlier dive?

Yes. The [S06 pressure audit](https://github.com/DenisSergeevitch/whales2human/pull/1927)
and [replay](https://github.com/DenisSergeevitch/whales2human/pull/2032)
prompted a [post-score check](startup-plan.md). We kept the original
pressure values and excluded the first five seconds only when finding
the first and last readings deeper than 20 m. On 134a the first such
reading moved from 0 to 309.12 s. This changed the bracket for S19A
line 3909 alone. The 183 main cases and all paired comparisons stayed
the same, including the one counterexample among ten empty intervals
with stricter bounds.

The stricter subset now has 162 windows, still 119 with any return
and 58 with both. For any return, losses K, T, R and M were .60873,
.61068, .56031 and .44708. For both roles, K, C, H and J were .65932,
.67673, .79938 and .79731. The main conclusions stand. A first deep
reading cannot establish when a tag was attached.

Using the inputs and variables from [Replay](#replay), run

```bash
python3 -B -I "$P/startup.py" . "$D" "$D/clall.txt"
```

## Replay

The analysis was checked with Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. The replay copies the [wear table](../behaviour-labels/deployments.csv) from the main repository checkout with its original S1639B checksum. Pressure files are pinned in the [manifest](../frame-qc/files.tsv). Run from the repository root. Set P to the directory containing this README. The example assumes `experiments/pause-coverage`.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=experiments/pause-coverage
D=$(mktemp -d)
mkdir "$D/S06"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
cp experiments/behaviour-labels/deployments.csv "$D/deployments.csv"
python3 -I experiments/frame-qc/get_inputs.py "$D/S06"
```

Save `clall.txt` from the Related Files link in the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) as `$D/clall.txt`. The scripts verify SHA-256 before analysis. To reuse existing downloads, set D to their directory and pass the existing click-file path as the final argument.

```bash
python3 -B -I "$P/run.py" . "$D" "$D/clall.txt"
python3 -B -I "$P/review.py" . "$D" "$D/clall.txt"
python3 -B -I "$P/views.py" . "$D" "$D/clall.txt"
python3 -B -I "$P/check.py" . "$D" "$D/clall.txt"
python3 -B -I "$P/next.py" . "$D" "$D/clall.txt"
```

Expect 183 included cases, 69 joint returns, 133 with any listing, 34 aligned comparisons and the two sets of lines above. [The scorer](run.py) prints held-day losses, sensitivity and rotations. [The clock audit](views.py) identifies the discrepant views. [The check](check.py) shares the input and ambiguity reader, sweeps through starts separately, fits pressure by a different optimizer, and estimates earlier clock offsets without the late marks on the first tag. It should recover K and M losses 0.62731838 and 0.45795180.

## Credits and reuse

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), [retagged table](https://doi.org/10.1080/09524622.2026.2684665) from Dominica Sperm Whale Project recordings. No separate dataset license identified. [S01](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma and colleagues (2024), Project CETI and DSWP, [dialogues](https://doi.org/10.1038/s41467-024-47221-8). The [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs and colleagues (2024), [pressure traces v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings), @yesetsissenov's derived wear limits, no separate table terms assumed.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original tag teams, including DSWP (2024 supplement). The archive replay uses only the latest listed click per matching deployment as a coverage check. No separate license identified. No recordings, input tables or detection series are redistributed.
