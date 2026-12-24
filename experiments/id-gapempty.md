# The largest height gap beat source prevalence but missed most marked Remote seconds

[Plan 914277fae](id-gapempty-plan.md) · [Code](id_gapempty.py) · [All seconds](id-gapempty-decisions.csv) · [Scores, groups and omissions](id-gapempty-summary.csv)

**Only the gap-alone comparison passed.** It reduced mean squared
probability error relative to predicting the training frequency
on both panels and after every date-group omission. At 0.5 it
flagged only 27.1% of marked Remote seconds, versus 86.4% on S04.
Adding strongest-peak contrast helped on S04 but gave worse Brier
error than even the constant on Remote.

| Test, model | Brier ↓ | Flagged among marked | Flagged among unmarked |
|---|---:|---:|---:|
| Remote, S04 prevalence |.2518|0/1523|0/2179|
| Remote, gap |.2310|412/1523|118/2179|
| Remote, contrast |.3221|33/1523|11/2179|
| Remote, both |.3222|30/1523|11/2179|
| S04, Remote prevalence |.2248|0/1163|0/2549|
| S04, gap |.1441|1005/1163|427/2549|
| S04, contrast |.1292|1162/1163|589/2549|
| S04, both |.1262|1160/1163|572/2549|

Unmarked seconds may contain real clicks. An alert is a prediction
about worksheet coverage. The results cannot measure sensitivity
to physical sources or support automatic exclusion of a recording.
The gap alone flagged none of the 13 Remote and only three of the
16 S04 seconds with more than 12 entries.

## Transfer limitations

Relative to the constant, the gap-only Brier gain ranged from
.0086 to .0308 over 23 Remote date-group omissions and .0722 to
.1013 over two S04 omissions. Only 14 of 23 individual Remote
groups showed that direction. Filename proxies stand in for some
dates. The combination beat all three alternatives on both S04
dates but only 11/27 S04 files. It failed under all Remote group
omissions. Training contrast scales differ substantially. The
log-contrast mean and SD were 5.87 and 2.44 on S04 versus 4.79
and 1.35 on Remote. Under the S04 fit, relative to its intercept
of −2.33 the combination had standardized slopes −.029 for gap
and 3.76 for contrast. No test-set recalibration was attempted.

## Coverage and checks

Use all 3,702 Remote and 3,712 S04 complete seconds. Positive means
any entry on the first worksheet. Four Remote and 463 S04 seconds
clipped and were retained. All seconds had 13 surviving peaks and
positive median absolute filtered amplitude. On the 2,657 shared
1–12 entry windows, all reference times and peak positions reproduced
[#2262](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount.md).
Use the largest log ratio of successive sorted heights after
>10 ms suppression, and log(1 + strongest height / median absolute
filtered amplitude). Fit logistic models on the other panel only.
The constant is the other panel's marked fraction. The fixed 0.5
decision threshold exceeds both constants.

A separate Newton solution reproduced the six sets of predictions
within 1e-6. In equal-weight summaries counts are literal and rates
use inverse group size weights, normalized over the relevant subset.
Adjacent seconds share filtering context. The same recordings have
been used repeatedly and S04 spans only two dates.

## Replay

Use #2262 Remote and S04 audio and worksheets in the repository
manifests, Python 3.11+, SciPy 1.17.1, NumPy 2.3.5, SoundFile 0.13.1
and xlrd 2.0.2. The script verifies worksheet and comparison-table
hashes, audio format and shared peaks. It does not hash full audio
files.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-decisions.csv" -o "$tmp/count.csv"
python3 -IB experiments/id_gapempty.py ../inputs "$tmp/count.csv"
git diff --exit-code -- experiments/id-gapempty-*.csv
```
