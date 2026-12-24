# WAV length carries catalogue information, but margins add no stable gain

[Plan](id-blindpadding-plan.md) · [Decisions](id-blindpadding-decisions.csv) · [Dates and omissions](id-blindpadding-summary.csv)

This chronological leakage control found **55/117 correct returning
labels** with click count and marked duration, and the same total
after adding the two margins. Removing one evaluation date changes
that difference from −9 to +17. Removing February 18 alone gives
the latter result. Restricting training and evaluation to single-clip
PCM components changes 46/84 correct to 31/84. The planned robustness
criterion failed.

| Input | Correct / 117 | Equal-date accuracy | Equal-component accuracy | Correct / wrong at .80 on returning clips | Issued / 10 new |
|---|---:|---:|---:|---|---:|
| Historical frequency | 36 | 37.3% | 29.2% | 0 / 0 | 0 |
| WAV length | 57 | 48.9% | 50.5% | 0 / 0 | 0 |
| Click count | 27 | 37.1% | 24.1% | 0 / 0 | 0 |
| Marked duration | 58 | 49.9% | 50.9% | 0 / 0 | 0 |
| Leading margin | 39 | 39.8% | 32.1% | 0 / 0 | 0 |
| Trailing margin | 38 | 39.3% | 31.1% | 0 / 0 | 0 |
| Both margins | 40 | 42.1% | 33.0% | 0 / 0 | 0 |
| Count and duration | 55 | 47.2% | 48.1% | 0 / 0 | 0 |
| Count, duration and margins | 55 | 54.3% | 47.6% | 5 / 0 | 0 |
| Acoustic profile and lag | 82 | 68.5% | 70.8% | 47 / 9 | 4 |
| Acoustic plus margins | 77 | 65.9% | 67.0% | 37 / 10 | 5 |

On January 26 adding margins to count and duration gained seven
correct guesses and on February 3 nine more. On February 18 it lost
17. The raw WAV length nearly reproduces the performance of marked
duration alone. The WAV includes both margins and the marked span.
A shortcut through the crop length is plausible even if margins
alone transfer poorly. The anchors use audio alignment. Neither the
boundary residuals nor acoustic features establish the caller.

## Panel

Drop every mapped clip touching any repeated anchor window, 30 of
231. January 23 supplies 74 history-only clips. All remaining
127 queries use strictly earlier data. All ten natural absences
are 5130 on February 1. Forced ranking assigns each a wrong name in
every model. The .80 columns are descriptive model-score cutoffs.
In the single-clip sensitivity 42 initial clips remain, followed
by 84 returning and only one naturally absent query. PCM components
do not cross dates. Date and component averages use returning-label
queries only. One date has just one query. No exact winner ties.

## Replay

Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. All feature inputs have
pinned hashes. The native length uses [the crop audit](https://github.com/alitsvin/whales2human/blob/aae77581ab0ae9554fe9cebf5a0b362e78423788/experiments/id-cropaudit.md).
The [pooledlag](id-pooledlag.md) reference uses only columns x9–x39.
The multinomial model weights each component once, estimating means
and scales on training days. An explicit Hessian Newton check
reproduced all 2,332 decisions including the frequency controls.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$base/aae77581ab0ae9554fe9cebf5a0b362e78423788/experiments/id-cropaudit-clips.csv" -o "$tmp/clips.csv"
python3 -IB experiments/id_blindpadding.py "$tmp/clips.csv" "$tmp/anchors.csv"
python3 -IB experiments/id_blindpadding_check.py "$tmp/clips.csv" "$tmp/anchors.csv"
git diff --exit-code -- experiments/id-blindpadding-*.csv
```

## Do the acoustics distinguish two supplied names on the same day?

In the [conditional comparison](id-blindwithin.md), both acoustics
and count plus duration and margins ordered the supplied groups
correctly on all six dates. Duration alone missed one date.
[Matching on rhythm](id-blindduration.md) left at most seven
disjoint comparisons on three dates, below the four-date minimum.
We did not score those matches. These data cannot establish an
acoustic advantage independent of rhythm.
