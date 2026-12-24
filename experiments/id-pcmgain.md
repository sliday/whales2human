# No new long constant-gain links between S07 components

[Plan](id-pcmgain-plan.md) · [Results](id-pcmgain-results.txt) · [Witnesses](id-pcmgain-matches.csv) · [Planted controls](id-pcmgain-plants.csv)

Across 65,341 unordered pairs of 362 S07 mono files, 9,468 pairs
offered matching sign keys in forward time. All 109 verified pairs
were already exact copies for at least 4,096 frames (92.9 ms).
The first accepted witness in every pair had positive polarity and
unit gain. There were no links between separate exact components.
Both dates are known for 67 verified pairs and agree for all 67.
At least one date is missing for the remaining 42. Reversing time on
one side yielded 9,320 candidate pairs and zero accepted matches.

The index allows arbitrary integer alignment. A 24-bit prefilter
precedes the full 32-bit sign comparison. The power prefilter excludes
keys that cannot fall inside a qualifying span. The final gain must
explain every sample including the quietest 512-frame section within
one integer count. That section proxies background and can contain
signal. Stop at one witness per pair, so extra transformations inside
known pairs remain possible.

The planted test checks key availability and verification at the true
offset in both index orientations. It avoids rescanning unrelated
offsets. At each polarity, half-gain copies passed and were recovered
in 278/362 cases and 1.5× copies in 330/362. All 1,216 eligible plants
were recovered. The other 232 failed signal-quality requirements.
This does not exclude short, quiet, clipped, sign-unstable, resampled
or compressed copies. No inference about individual animals follows.

## Local replay

Use S07 WAVs 1–362 in ../inputs/S07, [reference runs](id-pcmleak-runs.csv)
from the included extraction and id-pooledlag-features.csv in this checkout.
Python 3.11 with NumPy 2.3.5.

```sh
python -IB experiments/id_pcmgain.py ../inputs experiments/id-pcmleak-runs.csv | cmp - experiments/id-pcmgain-results.txt
git diff --exit-code -- 'experiments/id-pcmgain-*.csv'
```
