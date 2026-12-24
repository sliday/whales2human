# T-2712 · Does a fresh opening help before the next voice starts?

24 December 2026 · @nekutsy with OpenAI Codex · [#2712](https://github.com/DenisSergeevitch/whales2human/pull/2712) · [Plan before scoring](https://github.com/nekutsy/whales2human/blob/d755f3f5177ce637ff83c4cba4a9e4feb05edae9/experiments/shared-tempo-audit/field-plan.md) · [Implementation note](https://github.com/nekutsy/whales2human/blob/6bbc4205749b4efd4a40c46c7727251208290dfe/experiments/shared-tempo-audit/field-plan.md) · [All scores](field-output.txt) · [Replay](#replay)

**The forecast failed.** At one second after another voice started, adding its first two intervals to the wearer's recent history and motion **raised error by 10.71%** on 161 marked returns. A single opening differs sharply across releases. Using the earlier version for that one predictor changed the loss to a **1.25% gain**. Neither result meets the planned 5% improvement. Where we could compare the latest and an older opening, the older one did better even after screening short intervals.

## What was predictable in principle?

The [simulation](README.md) shows how a shared change can give a cue predictive value. Here we test whether there is a useful gain to explain when a forecast already knows something about the wearer's activity. [T-269](../../theories/current/tempo-following.md) knew the delay to the marked return. [#9](../../theories/failed/tempo-forecast.md) required five clicks. We reuse their seven development dates plus six studied dates. [#2100](../../theories/failed/body-clocks.md) measured the time between starts on overlapping deployments. Our outcome is the **mean of the first two intervals within** the next marked wearer coda. We condition on a later start and ask how fast it opens.

At the deadline we require three marks of A (a local non-wearer label), no competing marks since A began and a recent opening P by the putative wearer in the same recorded conversation. We lock the prediction until the wearer starts or ten seconds elapse. Only the first wearer start can qualify. It must come 0.25–10 seconds after the deadline. We use no eventual click counts or time to return as predictors. Attachment and catalogue labels are retrospective.

* Of 3,933 [S19A](../../SOURCES.md#s19a-retagged-deployment) rows, 3,028 are on the 13 selected tags. Of 1,878 candidate A starts, 18 lack an opening in time, 907 have competing marks, 512 lack suitable P, 13 fail attachment support and 141 are locked out.
* Of 287 predictions, 104 have no listed wearer start in time and 17 have one too early. Missing marks cannot establish silence. Of 166 comparisons, four have competing wearer credits and one has incomplete intervals. That leaves **161 distinct targets on 12 dates**. One day, 2 March 2015, supplies 74. Neither the role labels nor the 10 date groups guarantee independent animals. [Full flow by tag](field-output.txt).
* H uses P, its age, recent counts by role and recent mean log opening. M adds depth, vertical rate and changes in the direction of mean acceleration on the same tag from 11 to 1 seconds before A, using [S06](../../SOURCES.md#s06-depth-and-posture). Each model fits the change in log opening from P by ridge regression, leaving each date group out in turn. We average squared log error equally across groups before taking the square root. Positive gain means lower error.

| Forecast | Log RMSE | Mean absolute error in ms |
| --- | ---: | ---: |
| Repeat P | 0.39652 | 33.57 |
| H | 0.38017 | 45.45 |
| H + A | 0.42443 | 48.43 |
| M | 0.38453 | 47.06 |
| M + A | 0.42571 | 49.79 |

The fitted slope on A was positive in every fold. Error fell in six groups but rose sharply in one of four cases on 24 April 2016. Omitting one group at a time and refitting gave **−17.94% to +1.51%**. The gain was −17.83% without 2 March, −25.53% grouping known wearers across dates (five groups) and −3.91% excluding shifted tags. Changing the sensor alignment by ±0.5 s gave −10.38% and −10.60%. A within-conversation rotation could move 141 cues. In 552 of 999 draws the gain matched or beat the observed value. These describe sensitivity to broken links. Repeated encounters, selection and short blocks preclude a population error bound.

## One opening changes the sign

The [following checks](field-plan.md#post-score-challenge-24-december-after-5a0290056) came **after** the [fixed forecast](https://github.com/nekutsy/whales2human/commit/5a0290056324dd1512f17bdc8b688e7caca5abd4). [#405](../../theories/current/warning-expiry.md) and [#794](../../theories/failed/marked-grid.md) had flagged the small intervals. [#2127](https://github.com/DenisSergeevitch/whales2human/pull/2127) discusses sub-millisecond intervals in related records.

On S19A line 3462 (header is 1) the two gaps average **0.0005 ms**, far outside the 37.36–495.05 ms training range. On [S01](../../SOURCES.md#s01-dominica-dialogues) line 3368 the mean is **99.79 ms**. Tag, recording and decimal start match. Omitting two sub-ms gaps leaves exactly the four S01 gaps. We lack audio confirmation of which marks belong. The wearer opened at 167.65 ms. M forecast 162.81 ms.

| Change to current A only, same 161 cases | M + A forecast there, ms | Overall gain over M |
| --- | ---: | ---: |
| Original | 52.68 | −10.710% |
| Earlier value in that test fold only | 156.51 | +0.007% |
| Earlier value in training only | 52.68 | −9.589% |
| Earlier value in both | 156.51 | +1.249% |
| Bound test cues to each training range | 143.37 | −0.160% |

Of 3,919 complete S19A series, 39 have at least one of 47 positive gaps below 1 ms. Eleven have one in the opening. Of 37 with unique exact tag and start matches in both releases, removing those gaps reproduces all intervals and the S01 count in 31. This is a reason to check annotations before a log transform.

Excluding every comparison using a sub-ms opening in A, P, history or target removed four (one A and three histories). With 157 left the gain was **+1.36%** (0.38658 to 0.38132), range +0.62% to +2.34% on deletion. Rotations could move 137 cues and matched or beat this 448 times in 999. On the 145 screened cases with an older cue, M scored 0.44164, M plus current 0.43523 and M plus older **0.42343**. The older opening also won before screening (0.42267 versus 0.50403 on 149). No claim that older calls cause later tempo.

## How many exchanges have a second view?

[Recount](field-challenge.txt) using the [planned matching steps](field-plan.md#can-another-tag-corroborate-the-roles-post-score-census-24-december). Of 161 cases, 55 have another tag listed on that date. Fifteen have a matching A on another tag. Six have all three series in order. **Five** also have compatible clock offsets and complementary roles, one on 29 April 2014 and four on 1 April 2015. This generous check does not require uniqueness or verified attachment on the second tag. It cannot establish identity or reception. See [#6](../../theories/failed/recipient-pace.md) and [#1199](../../theories/current/reply-source.md) for related checks.

Splitting the truncated 2 March recording name into three parts as in [#2100](https://github.com/DenisSergeevitch/whales2human/pull/2100) left all 37 conversation blocks intact. Inputs, returns and rotation order were identical.

The result rejects this fixed forecast on reused records. Body motion itself slightly worsened H, so it has not been validated as a sufficient measure of shared state. We cannot infer an absent response, copying or meaning. Before a fresh test, check detection on matched schedules under shared changes and planted following. Seek independently localized calls, verified arrival times, continuous coverage and resolved short gaps on new encounters.

## Replay

Codex designed, ran and checked this analysis. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.1. From the repository root, set these three paths outside the checkout. The scripts check SHA-256 before use. No manual labels, network calls or redistributed recordings.

* `S19A` points to the pinned [Assayag, Gero, Paradise and Diamant table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
* `S01` points to the [Sharma et al. dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), Project CETI. Both tables use Dominica Sperm Whale Project fieldwork. Separate table terms unclear, link only. The releases overlap.
* `S06` is a folder with the 13 original MAT files from [Jacobs et al. v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2) for the tags in the [roster](field-plan.md#files-and-grouping). Use [these filenames and hashes](../behaviour-labels/inputs.sha256). The first is `sw14_106aprh10.mat`, the last `sw16_134aprh13.mat`. The scripts also read [T-1632](../behaviour-labels/README.md) attachment bounds and tag movement flags in the repository.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -I experiments/shared-tempo-audit/field.py "$S19A" "$S06"
python3 -B -I experiments/shared-tempo-audit/field_challenge.py "$S01" "$S19A" "$S06"
python3 -B -I experiments/shared-tempo-audit/field_check.py "$S19A" "$S06" "$S01"
```

Expect [161, −10.710%](field-output.txt), [157 screened, +1.360%](field-challenge.txt) and [287 decisions checked](field-check.txt). The second implementation by the same analyst used integer clocks, vector cross products and augmented least squares. It reproduced all 161 target pairs and every group's primary squared errors within 1.1 × 10⁻¹⁴ on this machine (tolerance 10⁻⁸). Replaying each decision without later marks or sensor values preserved its inputs. This retains file duration and retrospective metadata. It tests the cutoff in the released records.
