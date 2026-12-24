# Plan: does the Dominica coda catalogue hold on later tags? (re-check of Hear · held)

Owner @aklto, with Claude Code (Opus 5.5). Written 2026-12-22 before any
classification was run. Branch `recheck-hear-catalogue`.

## Which check this re-tests

The [progress table](../../README.md) counts **Hear** at 3 of 4 (found, held,
transferred) because "published catalogues sort codas by rhythm and tempo in
Caribbean and Pacific recordings". No independent re-check of the **held**
step is on record in LOG.md, DISCOVERY_REVIEWS.md or the open PRs (searched
for catalogue, type agreement, guy_coda_type, decision tree, 5R1, 1+1+3,
tempo type, held-out years). The question: if we freeze the rhythm-and-tempo
types the catalogue defines on its earlier recordings, do they sort codas
recorded years later, as labelled by a different annotation?

Closest open PRs (none freezes the catalogue and scores later years):

- #1029 (T03): the 2005–2012 Dominica catalogue stops at 10 clicks, so it
  cannot test W01. A coverage fact about the same file; it does no type
  assignment.
- #1594 (T-203 recheck): a held-out Pacific year can cross the 0.10 clan-mixture
  gate. It concerns clan repertoires, not whether type labels can be recovered.
- #1479: first calls of a catalogue day are ordinary. It uses catalogue labels
  as given.
- #86 (W04): cross-annotation reproduction of the fourth-click forecast. It
  compares annotations, not type templates.
- Merged T-852 ([gap-covariance](../../theories/failed/gap-covariance.md)):
  about 62% agreement for Pacific five-click types outside the area and years.
  It compares covariance models; it is not framed as a check of Hear, and it
  has no Caribbean or independently labelled test.

This study can **confirm or break Hear · held**. It cannot pass any new check.
A break would lower Hear from 3 to 2 (or to 1 if transferred also fails),
subject to the maintainer.

## Data (all already public, used outside the repository)

- [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`
  (SHA-256 `53dd44fb…6b45`): 8,719 codas, dates 2005–2016, `CodaType`.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) `retag.csv`
  (SHA-256 `17b37605…9856`): 3,933 tag codas 2014–2016 with `guy_coda_type`
  (expert labels released with the retagged table) and
  `decision_tree_coda_type`.
- [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv`
  (SHA-256 `96bbf264…acf`) for the secondary Pacific check.

Already seen before this plan: type and year counts of each file, the fact that
3,774 S19A codas share `codaNUM2018` with DominicaCodas (so the 2014–2016
DominicaCodas rows are the same recordings as S19A), and T-852's 61.82%
five-click Pacific agreement under leave-area-and-years-out
([gap-covariance](../../theories/failed/gap-covariance.md)). No accuracy of the
rule below has been computed. The Pacific part is therefore **exploratory**.

## Split

- **Train (choose the rule):** DominicaCodas rows dated 2005–2012 (4,930 codas;
  recordings disjoint from all S19A tags, which start 2014-04-16).
- **Test (primary):** every S19A row (2014–2016, 13+ tag dates) whose
  `guy_coda_type` is a type in the training library. Labels come from S19A,
  not from the catalogue file. All S19A dates are "spent" for listener tests,
  but none has been used to choose a coda-type rule; this is a held test of the
  catalogue, not of any listener claim.
- **Test (secondary labels):** the same rows scored against DominicaCodas
  `CodaType` (matched by `codaNUM2018`) and against `decision_tree_coda_type`.
- One event can appear on two tags. Primary uncertainty resamples whole
  **dates**, so duplicate views stay in one cluster. A sensitivity drops later
  views (same date, same `nClicks`, every gap within 2 ms, different `Tag`),
  following the W01 rule in [experiments/README](../README.md#which-recordings-count).

## Rule (frozen here)

- Library: training `CodaType` values with ≥20 training codas, excluding any
  label containing `NOISE`. Each type has a single click count (the mode).
- Features for a coda with n clicks: rhythm = ICI_i / Duration for i = 1..n−1,
  tempo = log(Duration).
- Candidates are library types with the same n. If none, the coda is
  **abstained** (counted, reported, scored as wrong in the primary).
- Template = training mean of each feature per type. Scale = pooled
  within-type SD per feature per click count (training only). Assign the
  candidate with the smallest standardized squared distance (equal priors).
- **Count-only baseline:** the most frequent training type for that click
  count.
- **Rhythm-only** (drops tempo) and **tempo-only** (log Duration only) variants
  are reported as diagnostics.

## Scores and verdict

Accuracy = share of test codas whose assigned type equals the label. Interval:
9,999 bootstrap resamples of test dates (seed 1). Counts at coda, tag and date
level, plus every abstention and the confusion of the largest errors.

1. **P1** accuracy ≥ 0.90, with bootstrap 2.5th percentile ≥ 0.85.
2. **P2** accuracy minus count-only ≥ 0.10, 2.5th percentile > 0.
3. **P3 (tempo)**: among test codas whose label is in a tempo family with ≥2
   library types (5R1/5R2/5R3, 4R1/4R2, 7D1/7D2, 1+31/1+32 when present),
   accuracy of the full rule ≥ 0.80 and ≥ 0.10 above always choosing the
   family's most common training type.
4. Every test date with ≥30 eligible codas reaches ≥ 0.80.

- **CONFIRMED** (Hear · held stands): P1, P2, P3 and P4.
- **BROKEN** (Hear · held fails this re-check): accuracy < 0.80, or the P2
  lower bound ≤ 0.
- **QUALIFIED** otherwise. If only P3 fails, the rhythm part held and the tempo
  split did not; the Hear status text would need to drop "and tempo".

## Secondary (Pacific, exploratory)

S02, same rule and features, label `coda_type`, train years ≤ 1999, test years
≥ 2000, bootstrap by date. Same thresholds are reported, but only as a
description: clans are confounded with years in S02 (see #1594), so a miss
cannot be split from a clan shift. It does not decide the verdict.

## Strongest rival and what this cannot exclude

The strongest rival is that the later labels were themselves produced by
applying the same catalogue to the new codas (a classifier or the same expert),
so agreement would measure consistency of one labelling procedure, not that
the categories exist in the sound. We record how `guy_coda_type` was made as
far as the S19A source states. A second rival is that the types are a
continuum cut at fixed places; P3 and the nearest-versus-second distance ratio
(share of test codas with ratio > 0.8, reported) look at that. Neither is
settled here; the check under test is **held**, not **settled**.

## Commands (planned)

```sh
python3 -I experiments/hear_catalogue.py --dominica $D/S01/DominicaCodas.csv --retag $D/S01/retag.csv --pacific $D/pacific_coda_data.csv
python3 -I experiments/hear_catalogue_check.py $D/S01/DominicaCodas.csv $D/S01/retag.csv
```

The second is a separately written recount of P1–P4 and the verdict.
