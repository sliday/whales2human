# Seven marks recover both names in 13 of 34 cases, but one missing name defeats the rule

[T-2173](https://github.com/DenisSergeevitch/whales2human/pull/2173) · [Plan a8ab64637](id-sevennames-plan.md) · [Decisions](id-sevennames-decisions.csv) · [All days and omissions](id-sevennames-results.txt)

**Both models fail.** On leaving out each test day, both gave the
right partition on every accepted two-row, two-name example. Giving
the naming rule perfect groups on all 34 positives still produced
13 false assignments in 68 tests with one true name removed.
On the group whose name was hidden, 12 of 13 errors substituted
5560 for 5561 or vice versa. One substituted 5703 for 5560. This
post hoc count follows each group separately. In component 304,
hiding 5561 moved 5560 onto its group and assigned 5703 to the
remaining group. Counting only the new name in each unordered pair
therefore gives 11 of 13 substitutions between 5560 and 5561. Removing both true names
instead produced zero assignments. A double removal alone would
therefore miss the failure.

## Held-day results

Reuse the 67 unclipped components of [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172).
Keep its S04 and Remote gates separately. Use the #1519 pulse-lag rule
on all available marks per proposed group. Each mark contributes a
441-sample absolute normalized autocorrelation. Take the earliest peak
of the mean curve at lags 89–220. Against per-label median reference
peaks from all other dates, require a unique minimum summed distance
over distinct ordered names with each distance <=4.41 samples. No
candidate pair supplied. Later reference days are allowed here.

| Front end | Positive groups passed / 34 | Exact names / all issued | Named negatives / 33 | One removed / reached | Both removed / reached |
|---|---:|---:|---:|---:|---:|
| S04 | 23 | 13/17 | 1 | 10/46 | 0/23 |
| Remote | 16 | 7/11 | 1 | 7/32 | 0/16 |
| Supplied grouping | 34 | 18/22 | — | 13/68 | 0/34 |

The 33 negatives include a same-name pair and a three-row mixture.
The supplied grouping control sees only positives. S04 and Remote
reach 38.2% and 20.6% recall but miss 80% precision. Over all
68 single removals, S04 and Remote issue 10 and 7 times. Conditional
on passing grouping, the rates exceed 10% after every date omission.
The eight positives with 5130 have only one other date for this label.
They account for 5/10 S04 and 4/7 Remote single-removal errors.

Using only the first two marks of each predicted group, refusing
short groups, gives S04 9/13 correct and Remote 5/8. Single-removal
errors remain 7/42 and 5/30 after reaching naming. With supplied
groups the corresponding results are 13/18 and 10/64.
[#1519](id-joint.md) got 9/10 correct on 77 ordered four-mark targets
and [7/30 masked attempts](id-joint-levels.md) after grouping.
The targets and sampling differ, precluding a direct gain claim.

## Earlier references only

Of 34 positives, Jan 23 has 11 with no history, Feb 1 has six
introducing 5130. All 17 received abstentions. Twelve of the remaining
17 are on Feb 3. S04 recovers 6/17, including five on that one day.
Remote gets 1/17 and supplied groups 9/17. Across all 67 windows,
S04 issues nine times and Remote four, each naming two negatives.
Among supported positives reaching naming, one removal yields 4/24,
2/14 and 7/34 assignments respectively. Two removals yield none.
The chronological evidence is sparse. These reused acoustically
linked labels and supplied marks cannot validate individual identity.

## Replay

Follow [#1399](id-pulse.md) for S01/S07 (Sharma et al., Paradise
et al. and DSWP, CC BY 4.0). Supply the 362 mono WAV files under
../inputs/S07. Python 3.11 and NumPy 2.3.5. Inputs are SHA-256
checked. The script rechecks all 231 stored reference peaks.
The decisions field grouped records agreement before any two-mark
requirement, usable counts entries reaching the naming test.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
mono=$base/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$mono/id-riskmono-support.csv" -o "$tmp/support.csv"
curl -fsSL "$mono/id-riskmono-decisions.csv" -o "$tmp/decisions.csv"
python3 -IB experiments/id_sevennames.py ../inputs "$tmp/anchors.csv" "$tmp/support.csv" "$tmp/decisions.csv" | cmp - experiments/id-sevennames-results.txt
git diff --exit-code -- experiments/id-sevennames-decisions.csv
```
