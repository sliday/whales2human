# Replay the two HARP clock predictions

[Plan](plan.md) · [T-2101](https://github.com/DenisSergeevitch/whales2human/pull/2101)
· [Source ledger](../../SOURCES.md#s2101h-california-harp-clocks)

From the repository root with curl, Python 3.12 and about 2.5 GB of
temporary space. No manual peak picking. A complete download can take
several minutes. Supply an existing directory holding the eight FLACs
by basename to skip the download. The scorer verifies full size and
the NOAA object MD5 before decoding. Remove any incomplete download
from that temporary folder before retrying.

```sh
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
"$d/env/bin/python" -I experiments/harp-clock/score.py "$d" > "$d/replay.csv"
diff -u experiments/harp-clock/results.csv "$d/replay.csv"
"$d/env/bin/python" -I experiments/harp-clock/check.py "$d"
```

Expect an empty diff at four decimals and eight OK lines. The second
implementation filters in five-second blocks, sums squares by index
and sorts window energies to check each contrast. It shares the decoder
and SciPy filter family. The first also checks each window by scalar
lookup. The file manifest lists NOAA keys, bytes and base64 MD5.

Each results row gives the rate and clock, mean observed and decoy
peak-to-median ratios in dB, their difference, the difference after
omitting the highest individual contrast, total high blocks in six
predicted and eighteen control windows, and the six separate differences.
At 200 kHz both clocks give the same windows and are printed once.
“High” counts 1 ms blocks, not independent clicks.

## Selection audit

The five Pm examples use different audio and separate labeled bouts
from [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425).
The scored 450 s include some time outside each label. The file clock
sets every window without consulting labels. The three other dates
test recording artifacts without selecting on species. No absence or
presence claim follows. All dates are used after this test.

| UTC date in 2012 | Our start | #1425 start | Pm bout start used for selection |
|---|---|---|---|
| Apr 08 |16:22:11|13:49:03|16:25:43.8|
| Apr 10 |00:05:18|—|—|
| Apr 13 |12:18:26|11:12:48|12:14:28.3|
| Apr 16 |21:07:31|23:00:01|21:12:13.5|
| Apr 17 |00:15:01|01:30:01|00:08:28.5|
| Apr 20 |00:07:31|—|—|
| Nov 02 |00:00:55|—|—|
| Nov 05 |05:18:25|03:50:55|05:20:12.0|

Checked upstream at 4ba6d7d26, [the prior file hashes](https://github.com/DenisSergeevitch/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-archives.sha256),
[issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739)
and PR searches for CINMS, HARP and DCLDE. No previous project
waveform analysis of these files found. The workshop annotations
predate this experiment. No claim of global first use or distinct whales.
