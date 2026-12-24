# T-2589 · The one-click gain met the threshold on 12 files but missed it on 32 with valid phase

[#2589](https://github.com/DenisSergeevitch/whales2human/pull/2589) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/one-pulse-photo/plan.md) · [Original output](../../experiments/one-pulse-photo/out.txt) · [Added checks](../../experiments/one-pulse-photo/sensitivity.txt)

**The planned selection gave 58.33% for one click against 36.11% for a uniform guess on 12 files. Keeping all files with valid phase readings gave 34.90% against 29.48% on 32 scored files. The 5.42 percentage point gain misses the planned 10-point threshold.** The data do not establish reliable identification from one click.

## Original analysis

Can the interval between pulses inside the first recorded click recover the photo ID linked to a dive? For each query, build a reference for each candidate from other dates on the same workbook sheet. Compare the first phase interval and the median of the first five with those references. Score a correct name with 1/k credit for a k-way tie for closest. Average over files within each test date and then give dates equal weight.

The original plan required valid phase, cepstrum and autocorrelation readings for all five clicks even for the phase comparison. All 39 files matched S120 on the corresponding dates, spanning 15 photo IDs. Of the 25 files with all three measurements, 12 could be scored on nine dates. The other 13 lacked a gallery with the right name and at least one other name. The five-click phase score was 50.00%. Removing each test date from the mean while retaining its reference role gave gains of 16.67–31.25 points for one click over guessing. The planned thresholds were met. On 31 March 2015 all three phase queries missed. The original one- and five-click scores for the cepstrum were 46.30% and 37.04%. For autocorrelation they were 11.11% and 38.89%.

## Post hoc checks after review

[The maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2589#pullrequestreview-6493765477) identified a selection problem. The original result depended on the availability of measurements unused by the phase classifier. All 14 excluded files have five valid phase readings and empty cepstrum cells for those five clicks. Two also have an invalid autocorrelation reading. Keeping phase alone makes all 39 files usable. Rebuilding the references changes which files can be scored, leaving seven without an eligible gallery. On the resulting 32 files over 16 dates, five clicks gave 31.25%. The one-click gain over guessing ranged from 0.44 to 8.00 points when omitting one test date from the average.

**Concentration by unit.** On the original 12 files the one-click credits were 0/1 on sheet A, 1/4 on F&U, 4/4 on J and 0.5/3 on R. Outside J that is 1.5 credits in eight files against 2.75 expected under uniform guessing. On the wider selection they were 2/7, 1/10, 8/10 and 0.5/5 respectively. These are sums of file credits, distinct from the date averages above. Sheet labels define the comparison groups. A sheet can cover more than one social unit.

**Name shuffles.** Within each selection, shuffle photo names across all usable files separately on each sheet. Keep pulse measurements, file dates and name multiplicities fixed. In each draw rebuild the other-date references, reapply eligibility and recompute the date means and uniform baseline. Use the original key order, sheets in first appearance order and Python Random(2589) restarted for each selection. Of 9,999 draws, 844 reached or exceeded the original one-click score and 3,691 reached or exceeded the wider score. With one added to numerator and denominator the one-sided Monte Carlo p values are 0.0845 and 0.3692. For the gain over each draw's own uniform baseline, the corresponding counts are 712 and 3,484 (p = 0.0713 and 0.3485). The number of scored files varied from 9 to 14 and from 21 to 34. These diagnostics assume labels can be exchanged between files within sheets. Repeated dives and date-specific conditions may violate that assumption.

The [#2547](https://github.com/DenisSergeevitch/whales2human/pull/2547) filter already used many pulse intervals to qualify a dive. The wider check still conditions on five usable phase values. The narrower [#2588](https://github.com/DenisSergeevitch/whales2human/pull/2588) comparison had two names available together. These echolocation files inherit camera-clock and photo-matching uncertainty. A photograph of the diving whale cannot verify which whale produced the sound. All checks reuse the same material.

## Reproduce

Mevorach et al. [S120](../../SOURCES.md#s120-dominica-pulse-intervals) (workbook license unspecified), Konrad et al. and DSWP [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) (CC0) via [@NikitaZhidkov’s file keys](https://github.com/NikitaZhidkov/whales2human/blob/36359c6c0e1e001c51a33647d2d7ace9a86c2b85/experiments/photo-names/output.txt). No source data included.

Use Python 3 with openpyxl. Download the pinned output.txt from the preceding link and the [S120 workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx). Both scripts check both hashes.

```sh
python3 -I experiments/one-pulse-photo/test.py output.txt IPI_dataset.xlsx
python3 -I experiments/one-pulse-photo/sensitivity.py output.txt IPI_dataset.xlsx
```

[Original analysis](../../experiments/one-pulse-photo/test.py) · [Post hoc analysis](../../experiments/one-pulse-photo/sensitivity.py). A separate local recount using scaled integer intervals, date-wise galleries and shuffled file indices reproduced the one-click means, gains and all four shuffle counts.

**Next test.** Retain each first click before any quality selection and allow unknown callers. No discovery changed. Hear stays at 3/4.
