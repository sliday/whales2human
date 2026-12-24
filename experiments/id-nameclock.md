# Adjacent alternating quartets exceed a conditional onset shuffle

[Plan](id-nameclock-plan.md) · [Shift support](id-nameclock-support.csv) · [Results and omissions](id-nameclock-summary.csv)

Exploratory analysis after seeing the alternating windows in #2312.
The 18 eligible merged components had adjacent ABAB in 15 cases
and ABBA in four, counting either orientation and allowing both.
The contrast of 11 exceeds 4.53 expected when two intact rows
are independently positioned within the component. The cropped
recordings are selected around marked rows. Independent starts
over their merged extent need not represent that recording process.

| View | Components | ABAB | ABBA | Observed difference | Mean shuffled difference | Fraction at least observed |
|---|---:|---:|---:|---:|---:|---:|
| Clean anchors | 18 | 15 | 4 | 11 | 4.531 | 0.0064 |
| Clean on retained subset | 11 | 8 | 3 | 5 | 1.935 | 0.0913 |
| Matched peak times | 11 | 7 | 2 | 5 | 1.824 | 0.1034 |
| Matched plus other fixed peaks | 11 | 5 | 0 | 5 | 1.579 | 0.0496 |

Much of the change occurs at subset selection. On the full clean
panel 13 components carry 5560/5561, contributing nine units of
contrast. Leaving out each date gives simulated tail fractions
0.0133–0.0331 for clean anchors and 0.0451–0.1450 with other peaks
held fixed. The last row's Monte Carlo standard error is about
0.0022. These conditional fractions do not validate synchronization
or identity. The same small set, dates and earlier analyses motivated
the question.

## What moved

Require exactly two labelled clips and both labels represented
on earlier dates. Component 226 had five clips and was excluded.
Use unique isolated anchors. Eleven components retained at least
two matches per clip in the 13 strongest separated peaks. Keep the
actual peak positions relative to the original row, preserving
displacements. For the last row, unmatched peaks stay fixed.
Keep original first and last marked samples and evaluated positions
inside the merged PCM extent. No interval is shortened to fit.
Only tested positions must remain over 441 samples apart.

Across 40 component-view combinations, single-row starts had
43,952–82,664 possible integer positions before separation checks.
Acceptance was at least 41.3%. Each 10,000 retained placements
had at least 9,146 distinct relative starts. Five of 400,000
placements left the relative start unchanged. The null permits
moving a row outside its original crop within the merged span.
It cannot model waveform clipping, unmarked clicks or reselection
of the loudest peaks after movement.

## Replay

Python 3.11 and NumPy 2.3.5. Inputs from [#2144](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
and [#2312](https://github.com/alitsvin/whales2human/blob/65c9a02fc08c77844ebda30a59b16c26cc1d201b/experiments/id-nameoverlap.md)
are hash checked. The second command replays and independently
counts all 400,040 actual and simulated orderings by substring.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for table in peaks decisions
do
  curl -fsSL "$base/65c9a02fc08c77844ebda30a59b16c26cc1d201b/experiments/id-nameoverlap-$table.csv" -o "$tmp/id-nameoverlap-$table.csv"
done
python3 -IB experiments/id_nameclock.py "$tmp/anchors.csv" "$tmp"
python3 -IB experiments/id_nameclock_check.py "$tmp/anchors.csv" "$tmp"
git diff --exit-code -- experiments/id-nameclock-*.csv
```

## Sensitivity to how clips were cut

[Exact counts](id-clockexact.md) confirm the simulation. For matched
peaks with other peaks held fixed, the tail fraction changes from
0.04857 to 0.07979 under the original WAV boundaries. Both models
allow much more variation in margins than observed. The
[crop audit](id-cropaudit.md) finds only one date and label pair
with exchangeable observed offsets under the stated constraints.
This fails the two-date requirement, so the empirical-offset test
stops at feasibility. These patterns cannot verify a second caller.
