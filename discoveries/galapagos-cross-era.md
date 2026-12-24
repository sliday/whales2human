# Galápagos coda length summaries in S02 (1978–2014) and S03 (2023)

**Track T-201** · owner @Serouce · [PR #201](https://github.com/DenisSergeevitch/whales2human/pull/201)
Context: [W01](closing.md), the open Pacific length split
[#184](https://github.com/DenisSergeevitch/whales2human/pull/184), the merged
descriptive clan split [#193](https://github.com/DenisSergeevitch/whales2human/pull/193),
and the Galápagos clan-mixture comparison
[T-203](galapagos-clan-mixture.md) ([PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203)).
Sources: [S02](../SOURCES.md#s02-pacific-codas) Galápagos (`GAL`) 1978–2014
(Hersh et al.) and [S03](../SOURCES.md#s03-galapagos-codas) Galápagos 2023 (Beguš).

## One sentence

S02 Galápagos rows from 1978–2014 have **5,008/10,959** codas with ≤5 clicks.
S03 rows from 2023 have **480/687** (69.87%), above every listed S02 clan
(maximum 67.70%, RI). The unchanged W01 rule finds a ≤11-click pool of 122/164
on S02 GAL and 13/18 on S03. These are sample summaries. Three selected
marginal ranges do not show that the whole distribution fits a common mix or
rule out annotation effects.

## Why this matters

#184 remains open. #193 merged as a descriptive split of the W01 matched rows
and does not establish a cause. This page reports length summaries for S02 GAL
(1978–2014) and S03 (2023) and applies the unchanged W01 rule to both
collections. T-203 already compared S03 lengths with a seven-clan mixture.

## What was done

Compare all S02 `GAL` rows (10,959 codas, 1978–2014) with all S03 rows (687
codas, 23 dates, 2023). The seven clan rows sum to 10,653. The other **306**
codas have clan label `#N/A`; **126** of them have at most five clicks. Those
306 count only in the pooled S02 GAL row. Length = positive-ICI count + 1
(trailing zeros stripped, as in closing.py). Opening pace = median first gap.
The W01 rule is **unchanged**. Uncertainty resamples recording dates within
each collection. Neither table has individual identity; **no recipient, hearing
or meaning claimed**. Both collections are reused elsewhere, so this is an
**exploratory reanalysis, not replication**.

## Results

| Group | n | Median clicks | Mean | ≤5 | ≤7 | ≥9 | Median gap1 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **S02 GAL** | 10959 | 6 | 6.20 | 0.457 | 0.749 | 0.136 | 195.3 |
| REG | 3813 | 7 | 6.93 | 0.316 | 0.645 | 0.179 | 207.0 |
| PO | 1865 | 6 | 6.43 | 0.397 | 0.751 | 0.108 | 204.0 |
| PALI | 1860 | 5 | 5.99 | 0.520 | 0.767 | 0.138 | 113.7 |
| SH | 1135 | 5 | 5.20 | 0.656 | 0.836 | 0.109 | 137.2 |
| SI | 903 | 4 | 5.23 | 0.672 | 0.896 | 0.086 | 251.0 |
| FP | 659 | 5 | 5.34 | 0.508 | 0.938 | 0.042 | 218.5 |
| RI | 418 | 4 | 5.29 | 0.677 | 0.773 | 0.156 | 65.2 |
| **S03** | 687 | 5 | 5.24 | 0.699 | 0.876 | 0.083 | 114.4 |

### Observed summaries

S02 GAL: 5,008/10,959 codas have ≤5 clicks (45.7%), median 6, ≥9-click fraction
0.136. S03: 480/687 have ≤5 clicks (69.87%), median 5, ≥9-click fraction 0.083.
The S03 ≤5 share is above every listed S02 clan: RI 67.70%, SI 67.22%, SH 65.55%,
PALI 52.04%, FP 50.83%, PO 39.73%, REG 31.58%.

### Gate 1 — short-coda screen fixed after the first look

The plan's section on data already examined lists the medians 6 and 5 and the
≥9-click fractions 0.136 and 0.083. Those four numbers were seen before the
thresholds were set, and they decide this screen. Gate 1 is therefore a screen
fixed after looking at these summaries, not a pre-registered test. Both
collections have median ≤ 7 clicks and ≥9-click fraction ≤ 0.20. That screen
is a sample summary, not a stability test. The plan followed that first look.

### Gate 2 — three marginal ranges

S03 median 5 ∈ [4, 7]; ≥9 fraction 0.083 ∈ [0.042, 0.179]; median gap1 114.4 ms ∈
[65.2, 251.0]. The frozen script labels this `consistent with clan mix`. Those
three selected ranges cannot show that the whole distribution fits a common mix
or rule out annotation effects. S03 carries no clan label.

### Gate 3 — difference from pooled S02 GAL

Date-bootstrap S03 − S02 GAL: median clicks **−1.0**, 95% interval
**[−1.00, 0.00]**; ≥9-click fraction **−0.053**, 95% interval
**[−0.088, −0.018]**. Only the second interval excludes 0. These intervals
describe resampled dates inside each collection. They do not separate era, clan
mix or annotation.

### Gate 4 — W01 ≤11-click pool (unchanged rule)

| Collection | Eligible | Issued | Within two | ≤11-click pool |
| --- | ---: | ---: | ---: | ---: |
| S02 GAL | 164 | 121 | 113/121 | 122/164 (**74.4%**) |
| S03 | 18 | 13 | 10/13 | 13/18 (**72.2%**) |

The ≤11-click pool is 122/164 (74.4%) on S02 GAL and 13/18 (72.2%) on S03.
That is a W01 sensitivity on these two samples. It does not show that the
length mix is independent of annotation. S03 within-two 10/13 reproduces the
launch `closing.py --galapagos` exactly.

## What this changes, and what it does not

- **Sample summaries only.** S02 GAL 1978–2014 and S03 2023 differ in the ≤5-click
  share (45.7% vs 69.87%). The W01 ≤11-click pool is 74.4% and 72.2% on the two
  eligible sets. 1978–2014 is 36 years inside S02; S03 is a separate 2023 collection.
- **No stability or clan-mix claim.** Testing stability would need an explicit time
  comparison with sampling and annotation uncertainty. Three marginal ranges do not
  establish a common mix. This exploratory result stays out of the discovery list.
- **No new discovery about meaning.** Caller-association structure only; no recipient,
  word or translation claimed. S03 is small (18 W01-eligible) and one collection.

## Strongest remaining rivals

S03 has no clan label, so clan mix cannot be confirmed; annotation boundary
convention (Beguš automated vs Hersh), recording equipment and era are confounded.
The thinner S03 long-coda tail could be annotation splitting ([T03](../theories/current/endings.md))
rather than repertoire. Confirmation needs clan-labelled, independently annotated
Galápagos recordings.

## Reproduce

Inputs outside the checkout; standard library only; SHA-256 checked. See
[experiments/README.md](../experiments/README.md#galapagos-cross-era).

```sh
python3 -I experiments/galapagos_cross_era.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
    --csv experiments/galapagos-cross-era-by-group.csv --boot 10000 --seed 201
python3 -I experiments/galapagos_cross_era_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv"
```

The first prints the length summaries, `Gate 1 ... True`, the frozen script label
`consistent with clan mix` for the three marginal ranges, the date-bootstrap
intervals `[-1.00, +0.00]` and `[-0.088, -0.018]`, and the W01 ≤11-click shares
(74.4% / 72.2%). That frozen label is not a claim that the full distribution fits
a clan mix. The second prints `OK: independent recount agrees on every decisive
count.`
