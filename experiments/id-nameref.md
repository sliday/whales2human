# Given both labels and the correct groups, two-mark delay ordered 14 of 20 and tied six

[Plan](id-nameref-plan.md) · [Code](id_nameref.py) · [Decisions](id-nameref-decisions.csv) · [Summary](id-nameref-results.txt)

**Fourteen strict successes, six ties, no strict reversals.** With
half credit per tie this gives 85% by second and 84.72% by component.
The earlier-frequency rule scored 50% and 47.22%. The test supplied
both true catalogue labels and their anonymous mark groups. This
does not measure detection, unseen-name rejection or validation of
a physical caller.

## Support and the order alternative

Start from the 21 namefour seconds with two historical labels and at
least two unique isolated marks each. In component 226 second 1, the
earliest two qualifying marks of one label crossed clips. Exclude it
under the single-clip rule. The 20 retained seconds share 18 components.
Each pair had both opening orders equally often, so a fixed order
chosen even with hindsight scores 50% by second. Order here refers
to the first selected mark inside the second, not whole-call onset.

| Pair | Smaller ID first | Components | Strict correct | Ties | Strict wrong |
|---|---:|---:|---:|---:|---:|
|5130 / 5561|1 / 2|2|2|0|0|
|5560 / 5561|7 / 14|13|8|6|0|
|5560 / 5727|2 / 4|3|4|0|0|

| February 2005 | Seconds | Components | Strict correct | Ties | Lag credit after omission | Earlier-frequency credit after omission |
|---|---:|---:|---:|---:|---:|---:|
|2|2|2|2|0|83.33%|50.00%|
|3|14|13|9|5|91.67%|66.67%|
|7|3|2|3|0|82.35%|47.06%|
|17|1|1|0|1|86.84%|47.37%|

The query-day omissions above hold the gallery rule fixed. The same
advantage holds with equal component weights. Enumerating all binary
swaps of the names attached to the two groups within each component
gave 32 / 262144 assignments at least as favorable as observed.
Restricting to assignments preserving first-label totals for every
pair gave 5 / 7392, under both weightings. These are conditional
reference counts on heavily reused recordings. Components from the
same date may share context. Five of the six rolecontrol later clip
pairs give strict successes and 309/304 ties here. They are reused
cases, not independent confirmations. The result warrants testing
mark choice and gallery sensitivity.

## Method and replay

Use the first two surviving marks of each label, unique 441-frame
windows separated by more than 441 samples from every other anchor
in the component. Use #1399's first maximum of mean absolute
normalized autocorrelation over lags 89–220 samples. Earlier clips
with any duplicate window are excluded. Compare each query peak
to the median of component medians of earlier clip peaks per name.
Minimize total absolute distance over the two permutations. Direct
dot products checked all query peaks, and independent enumeration
confirmed the conditional swap counts.

Use Python 3.11+, NumPy 2.3.5, S07 audio 1–362, #2144 anchors and
the local namefour table (5f9bc8a39). The script checks their SHA-256.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
python3 -IB experiments/id_nameref.py ../inputs "$tmp/anchors.csv" experiments/id-namefour-seconds.csv | cmp - experiments/id-nameref-results.txt
git diff --exit-code -- experiments/id-nameref-*.csv
```
