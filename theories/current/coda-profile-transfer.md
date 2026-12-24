# Within-coda timing profiles transfer by form in the Pacific catalogue

The frozen test found that the direction and magnitude of within-coda gap
slopes predicted a held-out context better when the donor had the same
catalogued form and click count. This is a descriptive result in an already
examined catalogue, not evidence of biological replication or of a whale
using the form to time its calls.

T-2018 · [#2018](https://github.com/DenisSergeevitch/whales2human/pull/2018)
· @SeiOkami with OpenAI Codex · 2026-12-23 · exploratory S02 reuse ·
[plan](../../experiments/coda-profile-transfer-plan.md), frozen in
`4d2cf307e8971e962e1c63254a828134b4f152b4` ·
[scorer](../../experiments/coda_profile_transfer.py) ·
[independent check](../../experiments/coda_profile_transfer_check.py) ·
[replay](../../experiments/README.md#within-coda-profile-transfer).

## Result

For each coda, the score is the slope of log gap duration over gap position.
A negative slope means gaps tend to shorten through the call; a positive
slope means they lengthen. Because all gaps are logged, multiplying every gap
by the same speed factor does not change this profile score. The target cells
hold catalogue form and click count fixed.

Across 3,304 supported date × location × clan × form cells on 195 dates, 21
years and all seven Pacific clans, the exact-form donor forecast had equal-date
mean absolute error **0.109747**. The count-only forecast had **0.205440** and
zero had **0.198527**. The exact-form loss was 46.5% lower than count-only and
44.7% lower than zero. Paired year-resampling intervals weighted equally by
sampled target dates were 0.086382–0.108274 and 0.065354–0.115317 for the two
gains. The earlier equal-year bootstrap sensitivity gave 0.083837–0.113722
and 0.085657–0.120275. Exact-form and count-only direction agreement were
81.3% and 75.5%. The exact-form forecast had lower cell error than count-only
in 2,434/3,304 cells, tied in none, and lost in 870; it beat zero in
2,235/3,304 and lost in 1,069. Omitting any one target year, clan or date
kept both gains positive. This passes the plan's frozen threshold for
within-catalogue profile transfer.

The planned count-only baseline is the median of form-cell median slopes
within each donor date × location × clan context, then averaged across
locations, dates and clans in the frozen order. Replacing the context median
with a mean gives equal-date MAE 0.207110. Pooling all unique raw coda slopes
of the target count within each donor context gives 0.212274. The primary
count-only result remains 0.205440.

## Limits and next test

The strongest rival is retrospective label construction. `coda_type` may
encode relative gap timing, which contributes to the slope being predicted.
Thus this result says that the catalogue's form-associated profile recurs
across its supported contexts; the label and profile are not independent
evidence. The equal-count baseline shows added predictive value for exact
forms, but it does not remove that circularity. S02 has no individual caller
identity, and rows, types and contexts are reused. This is not a transfer to
new animals, a causal account, a listener response, or a translation.

This differs from [#1460](pacific-form-tempo.md), which predicts the mean-tempo
contrast between two forms, and from [#1377](../failed/raw-final-gap-within-type.md),
which compares models of the raw final gap against opening tempo within
type-by-clan panels. Here the target is the within-coda ordered-gap slope at
fixed form and click count, and the forecast is trained across other clans
and years. A decisive next test needs new recordings with type labels fixed
independently of the scored intervals, or an independent form coding, and
caller-level grouping.

Data: Hersh et al. [S02](../../SOURCES.md#s02-pacific-codas), Pacific v2,
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
No source rows are included; S02's separate data license is unclear.
