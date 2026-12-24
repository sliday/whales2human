# Confidence ranking improves seven-mark grouping, but the error limit fails in Remote

[T-2167](https://github.com/DenisSergeevitch/whales2human/pull/2167) · [Plan 07bec49df](id-partitionrisk-plan.md) · [Decisions](id-partitionrisk-decisions.csv) · [Risk curves and omissions](id-partitionrisk-results.txt)

**Negative on the prespecified transfer criteria.** On Remote 30 of
221 accepted partitions are wrong, above the 10% limit. The rule also
splits 11 of 97 single rows, above 10%. The S04 result relies heavily
on one day. These panels were already used in
[#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166).
The experiment evaluates worksheet partitions conditional on selected
marks. It cannot count animals or identify callers.

## Frozen cuts, new decision to abstain

Keep the #2166 best spectral partition of seven shuffled marks among
63 unordered splits. Predict exact agreement using spectral variance
explained, centroid distance, residual gap to the second split and
agreement with the best log RMS partition. Fit a logistic model with
equal file weights on the opposite corpus. Select a threshold on
leave-one-file-out training predictions before fitting all training files.
The S04 training cutoff of 0.63865 retained 60/66 correct in calibration.
Remote's 0.71952 retained 163/181. Neither times nor labels enter the
features. Scores are used for ranking and thresholding.

| Test | Issued / eligible | Error / issued | Exact / doubles | False split / singles | Issued / 3+ rows |
|---|---:|---:|---:|---:|---:|
| Remote | 221/391 | 30/221 (13.6%) | 191/281 | 11/97 | 7/13 |
| S04 | 60/146 | 3/60 (5.0%) | 57/83 | 3/60 | 0/3 |

At original #2166 thresholds, spectral and level rules respectively
got 54/56 and 76/86 proposals right in Remote, 34/39 and 38/41 in S04.
The confidence model issues more. To isolate ranking, compare counts
correct at identical retrospective proposal totals.

| Test and budget | Full | Raw spectral | Level | Without agreement |
|---|---:|---:|---:|---:|
| Remote 221 | 191 | 182 | 144 | 188 |
| Remote same 221 by file | 191 | 186 | 142 | 191 |
| S04 60 | 57 | 45 | 47 | 55 |
| S04 same 60 by file | 57 | 49 | 46 | 57 |

Remote gains 4.1 percentage points over raw spectral globally and
2.3 within file, both below the required five. Dropping agreement
costs no hits at matched file counts. With only variance explained,
the separately calibrated model gets 59/61 in Remote and 52/68 in
S04. The full model's best quarter by score gets 94/97 and 36/36.
This budget uses the test score distribution and cannot serve as a
replacement cutoff.

Remote error stays at 12.6–15.3% on omitting each test file in turn.
Omitting each known date or undated group preserves a positive
Remote gain against both rankings. Without 20 May, S04 has five
windows and only one of two proposals correct, tying raw spectrum
and losing to level (2/2). Repeated files within sessions and shared
annotation conditions limit generalization.

## Replay

Credit Project CETI, DSWP and University of Haifa annotators via
Gubnitsky et al. See [S04](../SOURCES.md#s04-may-recordings),
[S62R](../SOURCES.md#s62r-remote-codas) and [date groups](remote-shortage-checks.md).
Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and
xlrd 2.0.2 with S04 and Remote under ../inputs. Manually save
[the pinned #2166 Python file](https://github.com/alitsvin/whales2human/blob/e616e9fa0b67f7e7f7f78f7fd55c941aa7ed0c42/experiments/id_trackcount.py)
as ../inputs/id_trackcount_e616e9fa0.py. Verify its SHA-256 before use.
The runner also checks this digest before execution in a temporary
directory and requires byte-identical upstream CSV, so platform
differences in floating point formatting can stop replay.

```bash
set -eo pipefail
echo '2ff49e89f8f3d46ac97771563ae2f5f1d13fff8cba8ed5a3472f69bb6feb74bf  ../inputs/id_trackcount_e616e9fa0.py' | shasum -a 256 -c -
python3 -IB experiments/id_partitionrisk.py ../inputs ../inputs/id_trackcount_e616e9fa0.py | cmp - experiments/id-partitionrisk-results.txt
git diff --exit-code -- experiments/id-partitionrisk-decisions.csv
```

In the CSV, full is the transferred probability and full_oof is the
same row's held-file score used to choose the opposite test's threshold.
Credit records correctness before abstention. Multiply by issued for
retained hits. The other fits follow the same convention.
