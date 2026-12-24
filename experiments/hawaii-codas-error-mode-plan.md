# [T-1539] Which error mode follows a planted Hawaii pulse?

## Question and prediction

When the Hawaii coda finder does not recover a planted coda whole but does return a nearby run, does it more often leave the insertion as a coda with extra/missing clicks (`changed`) or classify only another run (`other_run`)? Compare real transplanted codas with made/template insertions at the same encounter, crowding stratum and insertion level. The prediction is that made insertions have greater odds of `other_run` than `changed` compared with real insertions. A null or reversed contrast fails this prediction. This tests error composition after a detection, not overall recovery, and does not identify biological source identity.

## Closest work and prior exposure

The nearest result is the Hawaii planted-coda table of [T-1539](hawaii-codas-card.md), which reports recovery by loudness and number of directions. [#1919](https://github.com/DenisSergeevitch/whales2human/pull/1919) tests made-versus-real recovery loss under crowding; this plan instead compares the mix of the two non-whole detection outcomes conditional on detection. Both reuse the same five development encounters, so this is exploratory reuse, not a new encounter test. [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) study overlap and detection sensitivity. [#1786](https://github.com/DenisSergeevitch/whales2human/pull/1786) counts changed alarms under a different array subtraction/source-separation task.

## Data and unit

Use only the checked-in aggregate `experiments/hawaii-codas-planted.csv`, from NOAA PIFSC HICEAS 2017 / DCLDE 2022 S08. SHA-256: `8b78d6e164625f0c73030a72bc7f3d9458bcd5cd66d76a93ba9df0f0a9fb476e`. Its prior-use and source terms are recorded in [`SOURCES.md`](../SOURCES.md#s08-hawaiian-array) and [`hawaii-codas-card.md`](hawaii-codas-card.md#source-and-terms); follow NOAA attribution/reuse guidance and redistribute no audio. The experimental insertion is the conceptual unit, but the released counts cannot recover insertion IDs or pairing. The preserved comparison unit is each exact stratum `(encounter, directions, level_db_from)` appearing for both `how=made` and `how=real`. `directions` is the table's `0-2`, `3-5`, or `6+` crowding bin; `level_db_from` is the insertion level above background, in the table's 3 dB bins. It is not a detector score.

## Frozen calculation

For each common exact stratum, let `a=made.other_run`, `b=made.changed`, `c=real.other_run`, `d=real.changed`, and `n=a+b+c+d`. `whole` is a correct whole recovery and is excluded from the error-mode comparison; a lost insertion (`hidden - whole - changed - other_run`) is also excluded because it was not detected. Report all four counts and the recovered-error denominator `changed+other_run` separately for both conditions. Use every common stratum with `n>0`; do not select cells based on the observed contrast. The primary statistic is the Mantel–Haenszel common odds ratio across strata:

`OR_MH = sum(a*d/n) / sum(b*c/n)`.

An odds ratio above 1 means made insertions more often land in `other_run` than `changed`, relative to real insertions. Also compute this same statistic separately within each of the five encounters, retaining the same crowding/level strata. If either pooled sum is zero, report 0 or infinity as appropriate; if both are zero, the statistic is undefined. Make no event-level confidence interval or significance claim: the table has aggregate cells but no minute, clip, or insertion identifiers, and the five encounters are reused development data. The claim passes this directional check only if the pooled `OR_MH > 1` and at least four encounter-specific odds ratios are above 1 with both sums defined. Otherwise the prediction fails (or is unresolved if fewer than four encounter ratios are defined). Report cells and counts supporting every excluded/undefined ratio.

## Independent recount and replay

Implement a standard-library-only reader that validates the exact header, unique `(how, encounter, directions, level_db_from)` keys, nonnegative integer counts, and common-stratum membership. Recount the primary result directly from the CSV. Independently verify with a second implementation of the cross-product sums, traversing rows by encounter and stratum in reverse-sorted order and checking totals for `hidden`, `whole`, `changed`, `other_run`, and losses. Planned commands, from the repository root:

```sh
python -I experiments/hawaii_codas_error_mode.py
python -I experiments/hawaii_codas_error_mode.py --check
```

The check must reproduce the table of common strata, per-encounter odds ratios, pooled numerator/denominator sums, and the same verdict exactly. Do not inspect or calculate outcome summaries until the coordinator confirms a Draft and authorizes scoring.
