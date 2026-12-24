# Secondary pilot replay favors level over the second pair's delay

[Fixed plan ca0eff1ad](id-delayreplicate-plan.md) · [Results and omissions](id-delayreplicate-results.txt) · [Marks](id-delayreplicate-marks.csv) · [Time controls](id-delayreplicate-shifts.csv) · [Channel checks](id-delayreplicate-bands.csv)

On four qualifying pilot dates, second-pair delay reaches **67.144%**
balanced accuracy versus **76.121%** for level, 50% for nearest time
and 50.058% for the 29 circular shifts. The difference from level is
−8.977 percentage points. Level remains ahead after each date omission
by 0.241 to 17.294 points. The pilot alone falls short of five dates
and the 70% accuracy and 10-point level advantage criteria.
No pooling with the separate 53-date experiment.

## Fixed sample and scoring

Use the original 18 [prefixes](id-delayreplicate-prefixes.sha256)
from BLE, including the previous incomplete-prefix exclusion. Of
17 complete 15 s excerpts, 1,041 peaks on channel 1 gave 616
matches on channel 2. Four dates had two separated lag groups with
two or more marks per group per half. [Support](id-delayreplicate-support.txt)
is unchanged. Apply [#2187](https://github.com/DenisSergeevitch/whales2human/pull/2187)
at 464c799e196837d5ec972d81749aa0a92401fe0e with no changes to
event selection, bins, features, controls or thresholds. Compare
early medians with late marks on channels 3 and 4. Average recalls
within group and then equally across dates. Pooled credit would
reverse the ranking, 100.5/140 for delay against 97/140 for level.

| Date | Early median lags in samples | Early modal shares | Late counts | Delay | Level | Shifted |
|---|---|---|---|---:|---:|---:|
| 2019-01-31 | 5, 4 | 20/20, 8/11 | 24, 9 | 88.89% | 72.92% | 51.70% |
| 2019-04-10 | −4, −5 | 24/29, 13/23 | 26, 32 | 79.69% | 69.11% | 48.53% |
| 2020-06-12 | 0, 0 | 9/9, 3/3 | 11, 2 | 50% | 77.27% | 50% |
| 2020-06-16 | −5, −5 | 6/6, 26/26 | 9, 27 | 50% | 85.19% | 50% |

No date satisfies both 75% early modal support per group and a
one-sample median difference. Both June examples have perfectly
consistent early lags within each group but identical medians across
groups. Every later distance comparison ties and gets half credit.
Equipment and date vary together here, with AMAR384 in 2019 and
AMAR705 in 2020.

## Channel dependence

No two raw channels were exactly equal. On April 10 and June 12,
the three pairings among channels 2, 3 and 4 had absolute raw
correlations >=.99. The [follow-up](id-delayreplicate-plan.md)
at 6d4bbc333 was specified after seeing those flags. On these dates,
below 1 kHz, peak absolute correlations over pairs reached .999 and
.998. In the 2–7.5 kHz working band, even allowing ±8 samples,
the maxima were .508 and .337. Both raw flags disappear in band.
This is compatible with common low-frequency input. It cannot
establish an electronic cause, independent signals or source identity.
No dates were removed based on the diagnostic.

## Local replay

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
via University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI. Existing files only. Python 3.11, NumPy 2.3.5, SciPy 1.17.1
and soundfile 0.13.1. No recordings redistributed.

```bash
set -eo pipefail
python3 -IB experiments/id_delayreplicate.py ../inputs/holdchannel | cmp - experiments/id-delayreplicate-results.txt
git diff --exit-code -- experiments/id-delayreplicate-*.csv
```

## Obtaining the pilot audio

Use the first 1,048,576 bytes of each FLAC in the [frozen list](id-delayreplicate-files.txt).
The script checks [prefix hashes](id-delayreplicate-prefixes.sha256)
before reading each excerpt. To populate an empty input folder:

```bash
set -eo pipefail
mkdir -p ../inputs/holdchannel
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r name; do
  device=$(printf '%s' "$name" | cut -c1-7 | tr '[:upper:]' '[:lower:]')
  curl -fsSL --range 0-1048575 --max-filesize 1048576 \
    "$base/adeon_ble_${device}.1-2-3-4.16/audio/$name" \
    -o "../inputs/holdchannel/$name.prefix"
done < experiments/id-delayreplicate-files.txt
```
