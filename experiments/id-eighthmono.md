# The eighth-peak gap improved pooled scores but both gains reversed without January 23

[Plan d75bb426f](id-eighthmono-plan.md) · [Code](id_eighthmono.py) · [Decisions](id-eighthmono-decisions.csv) · [All date groups and omissions](id-eighthmono-summary.csv)

**The planned transfer test failed.** Both frozen models improved
the Brier score for recovering all seven worksheet marks on 67 S07
windows. Both performed worse than their height baseline when
January 23 was removed. That date supplied 26 windows and seven
complete sets. Removing any other date preserved both improvements.

| Training, target subset | Complete / windows | Training prevalence | Relative height | Height and gap |
|---|---:|---:|---:|---:|
| Remote, all |17/67|.1992|.1918|.1621|
| Remote, January 23 |7/26|.2038|.1938|.0347|
| Remote, other dates |10/41|.1963|.1906|.2429|
| Remote, single |12/31|.2384|.2381|.1734|
| Remote, double |5/35|.1666|.1534|.1561|
| S04, all |17/67|.2800|.1899|.1384|
| S04, January 23 |7/26|.2783|.1971|.0320|
| S04, other dates |10/41|.2811|.1854|.2059|
| S04, single |12/31|.2654|.2640|.1698|
| S04, double |5/35|.2921|.1284|.1143|

All three numeric score columns give squared probability error,
lower is better. The remaining three-row window was incomplete.
With equal weight for each of seven dates the Remote comparison
reversed (.1950 augmented vs .1899 base), while S04 retained a
smaller gain (.1666 vs .1852). The same S07 outcomes are reused for
both evaluations. Only five positives constrain double-row estimates.

## What was transferred

Apply [#2255](https://github.com/alitsvin/whales2human/blob/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-results.txt)
training means, standard deviations and slopes without updating them.
The baseline divides seventh height by median absolute filtered
amplitude. The augmented fit also uses log seventh-to-eighth height
ratio. Training constants are 138/391 for Remote and 81/146 for S04.
All contexts had positive median and eighth height.

Reconstruct [#2175](https://github.com/alitsvin/whales2human/blob/a17e3aa00f8075aa1d372590a1ecdd2ce0c70c47/experiments/id-sevensearch-decisions.csv)
common PCM with [#2144 offsets](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).
The 44.1 kHz search uses native grid rounding and a 1,102-sample
margin. Original seven picks and match counts reproduced exactly.
Repeated maximum selection with neighborhood removal verified all
eight ranks. Decisions store times in descending height order.
No re-estimation on S07. These selected intervals have known
approximate endpoints, known count and acoustically derived
references. They have been analyzed repeatedly. Completeness predicts
worksheet coverage only, regardless of split or caller.

## Replay

Use repository S07 mono WAVs, Python 3, NumPy 2.3.5 and SciPy 1.17.1.
Only pinned data tables are fetched.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$base/a17e3aa00f8075aa1d372590a1ecdd2ce0c70c47/experiments/id-sevensearch-decisions.csv" -o "$tmp/search.csv"
curl -fsSL "$base/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-results.txt" -o "$tmp/models.txt"
python3 -IB experiments/id_eighthmono.py ../inputs "$tmp/anchors.csv" "$tmp/search.csv" "$tmp/models.txt"
git diff --exit-code -- experiments/id-eighthmono-decisions.csv experiments/id-eighthmono-summary.csv
```

## Post hoc check using only the gap

[Separate plan 0c9109b62](id-eighthmono-gap-plan.md) · [Code](id_eighthmono_gap.py) · [Per window](id-eighthmono-gap-decisions.csv) · [All comparisons](id-eighthmono-gap-summary.csv)

The [#2255 gap-only control](https://github.com/alitsvin/whales2human/blob/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls.md)
outperformed the two-feature model in its original transfers. Here
both gap-only models scored worse than the two-feature models on
all S07 windows pooled and after every date omission. Omitting
January 23 again reversed both improvements over height alone.
The primary failure stands.

| Training | Gap alone | Both | Gap alone without January 23 | Both without January 23 | Gap alone singles / doubles |
|---|---:|---:|---:|---:|---:|
| Remote |.1678|.1621|.2488|.2429|.1776 / .1630|
| S04 |.1524|.1384|.2295|.2059|.1684 / .1420|

Equal-date gap-only errors were .2007 and .1836, respectively.
Reconstruction by BFGS on the original source tables reproduced
the held-corpus probabilities within 5e-13. No fitting on S07.
After the primary replay run these commands in the same shell.

```bash
curl -fsSL "$base/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-decisions.csv" -o "$tmp/original.csv"
curl -fsSL "$base/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls-decisions.csv" -o "$tmp/controls.csv"
python3 -IB experiments/id_eighthmono_gap.py "$tmp/original.csv" "$tmp/controls.csv"
git diff --exit-code -- experiments/id-eighthmono-gap-decisions.csv experiments/id-eighthmono-gap-summary.csv
```
