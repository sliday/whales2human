# Prior peak normalization gains six May agreements in one file

[Plan](id-hydrocontext-plan.md) · [Frozen choices](id-hydrocontext-proposals.csv) · [References](id-hydrocontext-decisions.csv) · [Files and omissions](id-hydrocontext-summary.csv)

**Transfer failed the omission criterion.** At the original number of
offers per file, normalizing each recorder by its earlier peak spectra
gained six timing agreements in May and two in June. All six May gains
came from 09:32. Dropping that window leaves one agreement out of
six offers for both rules. June improved by one in each later window.

| Later files | Method | Correct top / linked | Offers | Agree | Wrong linked | No time link |
|---|---|---:|---:|---:|---:|---:|
| May, 420 queries | Raw | 19/74 | 36 | 1 | 1 | 34 |
| | Prior peaks | 22/74 | 36 | 7 | 1 | 28 |
| | Background | 20/74 | 36 | 1 | 0 | 35 |
| June, 218 queries | Raw | 42/52 | 28 | 26 | 1 | 1 |
| | Prior peaks | 43/52 | 28 | 28 | 0 | 0 |
| | Background | 43/52 | 28 | 27 | 1 | 0 |

With the local clock reference the corrected June count falls to
27/28, matching background. May stays at 7/36. Applying the unchanged
raw gap cutoff instead of matching workloads gives 5/9 in May and
34/35 in June for peak normalization. Its effective coverage changes
in opposite directions across the two dates.

## Earlier next-minute windows

On the separate #2151 files including unlinked queries, raw May
gave no offers. At its cutoff prior peaks returned three, one on
the wrong linked candidate and two without time links. Correct
top rankings fell from 10/63 to 7/63. In June at equal volume raw
agreed 28/37, prior peaks 27/37 and background 29/37. All three
ranked the time link first in 30/30 linked cases.

## What was measured

For each channel, estimate a median unit spectrum per bin from
6–113 peaks at seconds 1–19 of the same file. Divide spectra
from the separately filtered later block by these scales and
normalize again. The control uses earlier tiles away from peaks.
Rank by cosine distance across all second-device candidates.
No timestamps or timing matches enter the ranking. The matched
budget uses the raw rule's count and the highest relative gaps
in each file. The raw cutoff is 0.20457400070136805.

Prior peaks may capture changes in transient composition as well
as frequency response. The two dates reuse devices, windows and
earlier results. Timing references within 3 ms after fixed offsets
or local corrections are proxies. A missing link need not mean
a missing event. No physical source or catalogue label is verified.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use original
WAV members named in the two manifests, from [#2151](https://github.com/alitsvin/whales2human/blob/a32f07df579fe7fe44603336532a3ae067b3dcb4/experiments/id-hydroblind.md)
and [#2154](https://github.com/alitsvin/whales2human/blob/62e4d7da35025cb3c269661dae8e297282b1cfe9/experiments/id-hydrohold.md).
Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. Input hashes are
checked. The program verifies all 949 raw queries against #2155
and repeats cosine ranking independently with SciPy.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
get_table() {
  curl -fsSL "$base/$1/experiments/$2" -o "$tmp/$2"
}
get_table a32f07df579fe7fe44603336532a3ae067b3dcb4 id-hydroblind-hashes.txt
get_table 62e4d7da35025cb3c269661dae8e297282b1cfe9 id-hydrohold-hashes.txt
get_table 5e5edbe74e64d6d9c45af4c32eb99918750aab87 id-phasebank-decisions.csv
python3 -IB experiments/id_hydrocontext.py ../inputs/externalpanel/wav "$tmp"
git diff --exit-code -- experiments/id-hydrocontext-*.csv
```

## Why can a confident retrieval disagree with the recording clock?

The [candidate audit](id-hydropool.md) finds no above-threshold peak
within 3 ms for all 28 unlinked May offers. In the [wrong-minute
control](id-hydrodecoy.md), a single unrelated peak attracted 59 raw
June offers. Earlier peak normalization reduced the count to one.
The three earlier windows showed no reduction under replacement.

[Reciprocal matching](id-hydromutual.md) removed five of six
wrong-minute offers after prior-peak normalization, losing one
intact timing agreement. Against a forward ranking at equal
volume, only one June event separated the two rules.
