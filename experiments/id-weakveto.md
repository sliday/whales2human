# Reciprocal weak peaks still match unrelated minutes

Local [plan](id-weakveto-plan.md) · [Code](id_weakveto.py) · [Proposals](id-weakveto-proposals.csv) · [Windows and dates](id-weakveto-summary.csv)

**The rejection test failed.** In May reciprocal selection
preserved two more agreements than a matched-volume forward gap
ranking. In June neither method had any. The frozen #2155
strong-link cutoff of 0.2769037594651947 rejected everything,
including all 29 intact agreements. The largest observed gap
across the four comparisons was 0.25676.

Use all 638 [hydroblindweak](id-hydroblindweak.md) queries
before consulting timing or weak-link status. Require unique
reciprocal preferences across the full query pool. Compare with
the highest forward relative gaps at identical counts per file.
A top-one result counts only if its peak center is within 3 ms
of the original fixed clock reference.

| Full pools | All queries | Top agreements | Reciprocal agreements / offers | Refused | Gap agreements / offers | Wrong-minute offers / refusals |
|---|---:|---:|---:|---:|---:|---:|
| May 12 |420|29|21 / 73|347|19 / 73|74 / 346|
| June 13 |218|0|0 / 49|169|0 / 49|42 / 176|

The 21 May agreements lost eight from the unrestricted ranking.
At 09:28, 09:32, 09:57 and 10:05 the reciprocal minus gap
differences were −1, 0, +2 and +1. Restricting after ranking to
original below-threshold cases, reciprocal kept 62 of 334 in May
and 34 of 143 in June. Gap kept 50 and 25 respectively. All
observed agreements belonged to that subset. Unlinked intact
offers lack validation, and each wrong-minute offer is false
for exact event retrieval.

## Equal pool sizes

After matching candidate counts within each device pair,
reciprocity issued 74 intact and 71 wrong-minute offers in May,
46 and 40 in June. Corresponding refusals were 346 and 349,
172 and 178. Intact May agreement was 17 versus 15 by forward
gap at 74 offers, with 25 before rejection. June again had zero.
The number of returned pairs alone barely distinguished the
unrelated minute. Recordings share hardware and session context.
This test cannot validate a caller or the nature of the signals.

## Replay

Follow [hydroweak](id-hydroweak.md) for WAVs, versions and
temporary inputs. Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

```bash
python3 -IB experiments/id_weakveto.py ../inputs/externalpanel/wav \
  "$tmp/hashes.txt" "$tmp/trace.csv"
git diff --exit-code -- experiments/id-weakveto-*.csv
```

The optional fourth argument points to the directory of the
hydroblindweak proposals and pools. The script checks their hashes,
reproduces all 638 original winning peaks and correlations,
and verifies equal selection mass and unique reciprocal targets
in each file before reading timing references.
