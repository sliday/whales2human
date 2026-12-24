# Plan · Galápagos coda structure across 36 years and two annotation teams

Status: **frozen before scoring.** Owner @Serouce. Parent context:
[W01](../discoveries/closing.md) and the Pacific ceiling qualifications
[#184](https://github.com/DenisSergeevitch/whales2human/pull/184) /
[#193](https://github.com/DenisSergeevitch/whales2human/pull/193). Sources:
[S02](../SOURCES.md#s02-pacific-codas) Galápagos (`GAL`) rows 1978–2014 (Hersh et
al.) and [S03](../SOURCES.md#s03-galapagos-codas) Galápagos 2023 (Beguš). These two
Galápagos collections have never been compared here.

## The question

#184/#193 showed the Pacific W01 advantage is largely a counting ceiling on short
(≤11-click) codas, and that PALI's Galápagos gain is ceiling-driven. That rests on
Galápagos codas being **short**. Is this short-coda structure a stable regional
signature across 36 years and two annotation teams, or did it change?

**Hypothesis (falsifiable).** The S03 (2023) coda length and opening-pace
distributions fall **within the envelope of the S02 GAL clan-specific distributions**
(1978–2014). If so, no temporal shift is needed to explain S03 — its differences are
consistent with clan composition. **Falsified** if S03 lies outside the range of
every S02 clan on length and pace (a clan mixture cannot then explain it).

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Unit | One coda. Group by recording date for uncertainty. |
| Collections | S02 `loc=='GAL'` (all rows, all clans, 1978–2014) vs S03 (all rows, 2023). |
| Length | nClicks = count of positive ICI + 1 (trailing zeros stripped, as in closing.py). Report median, mean, fractions ≤5, ≤7, ≥9. |
| Opening pace | Median first gap (ICI1) over all codas; and the W01 opening pace where eligible. |
| Clan envelope | S02 GAL per-clan (REG, PO, PALI, SH, SI, FP, RI) length and pace summaries. S03 has **no clan label**; compare S03 to the per-clan range and to the pooled S02 GAL. |
| W01 cross-era | Apply the **unchanged** W01 rule to both: eligible, issued, within-two, remaining-click histogram, and the ≤11-click (ceiling-trivial) fraction of eligible. |
| Caller / recipient | Producing whale; neither table has identity. **No recipient claim.** |
| Split | By recording date. Nothing fit on outcomes. Both collections reused elsewhere → **exploratory reanalysis, not replication.** |

### Scores and frozen gates

1. **Stability of the short-coda signature:** both collections have median nClicks
   ≤ 7 and ≥9-click fraction ≤ 0.20. (Descriptive confirmation of the regional
   short-coda structure underlying #184/#193.)
2. **Clan-envelope test (primary):** S03's median nClicks and ≥9 fraction each lie
   within [min, max] over the seven S02 clan values, **and** S03's median first gap
   lies within the clan first-gap range. → "consistent with clan mix". If S03 is
   outside the clan range on length **and** pace → "clan mix insufficient".
   Otherwise "inconclusive".
3. **Difference from pooled S02 GAL:** a date-bootstrap 95% interval for the
   S03 − S02GAL difference in median nClicks and ≥9 fraction (resampling dates
   within each collection). Report whether it excludes 0.
4. **W01 ceiling cross-era:** report the ≤11-click fraction of W01-eligible codas
   in each collection (the ceiling pool share).

Gates fixed now; none relaxed after scoring. A descriptive comparison cannot
attribute differences to era vs clan vs annotation; that limit is stated, not a gate.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted structure: S02 GAL n=10,959 (median 6 clicks, ≥9 fraction
0.136, median first gap 195.3 ms, W01 eligible 164); per-clan medians 4–7. S03
n=687 (median 5, ≥9 fraction 0.083, median first gap 114.4 ms, W01 eligible 18, 23
dates). These are exploratory; the formal analysis re-derives them with uncertainty
and an independent check. Gates above are fixed independently of these numbers.

## Verification plan

- `experiments/galapagos_cross_era.py` parses both CSVs (SHA-256 checked), prints
  the length/pace summaries per collection and per S02 clan, the clan-envelope
  verdict, date-bootstrap difference intervals, and the W01 cross-era ceiling
  shares.
- `experiments/galapagos_cross_era_check.py` is a **second implementation** (own
  parsers and summaries; imports neither the analysis nor closing.py) that must
  agree on every published count.
- Inputs outside the checkout; only derived aggregates and scripts committed.

## Review correction (2026-12-21)

The maintainer asked to limit the public summary to observed sample counts and
the W01 sensitivity. S02 GAL has 5,008/10,959 codas with at most five clicks;
S03 has 480/687 (69.87%), above every listed clan. Three marginal ranges do not
establish a common mix or rule out annotation effects. The exploratory result
stays out of the discovery list. Frozen gates are unchanged.
