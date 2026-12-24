# Replay the click bandwidth test

[T-2107](https://github.com/DenisSergeevitch/whales2human/pull/2107) ·
[Frozen plan](plan.md) · [Input versions and clarification](implementation.md) ·
[Two hydrophones](#two-synchronized-hydrophones) ·
[Four hydrophones](#four-synchronized-hydrophones)

## California and Svalbard

Run from the repository root in Bash or Zsh with curl, Python 3.12 and about 2.3 GB
of temporary space. If the input files are already available, set
`d` to their directory and skip the download commands. The scorer
checks the full length and MD5 of each NOAA file and the SHA-256 of
the original Arctic ZIP before decoding. No manual peak picks.

```sh
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
while IFS="$(printf '\t')" read -r date site key remaining; do
  case "$key" in
    dclde/*) curl -fLSs --retry 2 "https://storage.googleapis.com/noaa-passive-bioacoustic/$key" -o "$d/${key##*/}" || break ;;
  esac
done < <(cat experiments/click-bandwidth/inputs.tsv experiments/click-bandwidth/extension.tsv)
curl -fLSs --retry 2 https://pmc-oa-opendata.s3.amazonaws.com/PMC10924940.1/41598_2024_56287_MOESM1_ESM.zip -o "$d/arctic.zip"
"$d/env/bin/python" -I experiments/click-bandwidth/score.py --planted
"$d/env/bin/python" -I experiments/click-bandwidth/score.py "$d" --arrivals "$d/fft-arrivals.csv" > "$d/results.csv"
"$d/env/bin/python" -I experiments/click-bandwidth/score.py "$d" --direct --arrivals "$d/direct-arrivals.csv" > "$d/recount.csv"
diff -u experiments/click-bandwidth/results.csv "$d/results.csv"
diff -u "$d/results.csv" "$d/recount.csv"
diff -u "$d/fft-arrivals.csv" "$d/direct-arrivals.csv"
"$d/env/bin/python" -I experiments/click-bandwidth/score.py "$d" --extension --arrivals "$d/extension-fft.csv" > "$d/extension.csv"
"$d/env/bin/python" -I experiments/click-bandwidth/score.py "$d" --extension --direct --arrivals "$d/extension-direct.csv" > "$d/extension-recount.csv"
diff -u experiments/click-bandwidth/extension-results.csv "$d/extension.csv"
diff -u "$d/extension.csv" "$d/extension-recount.csv"
diff -u "$d/extension-fft.csv" "$d/extension-direct.csv"
```

Expect the synthetic 4 ms recovery message and all six diffs empty.
The recount replaces FFT autocorrelation with direct products at each
trial lag. It shares the decoder, filtering, candidate selection and
decision rule. A successful recount verifies arithmetic for these inputs.

[Initial results](results.csv) and [extension results](extension-results.csv) show full 250 ms blocks, exclusions in screen order,
retained opportunities, hits, and missing reduced-band estimates.
Incomplete last blocks are discarded for all settings. A first-miss
locator is `center/reference/estimate` in native samples, measured from the
first sample in the file. Divide by `rate_hz` to get seconds. An absent
estimate is written as `absent`; the first-miss field is blank if all
opportunities hit or if the file lacks opportunities. `--arrivals` exports
all retained locators locally.

## Two synchronized hydrophones

[Plan and UTC intervals](pair-plan.md) · [Failed prediction](../../theories/failed/click-bandwidth-pair.md) ·
[S09 credit and terms](../../SOURCES.md#s09-whalesonic)

Run separately from the repository root with curl, Python 3.12 and
about 2.5 GB free. Use a working directory outside the repository.
The downloader uses the [existing HTTP range reader](../lead_download.py)
to read HDF5 timing, sensor metadata and the relevant pressure chunks.
It checks each new or cached 600 s extract against [pair.sha256](pair.sha256)
(60 million little-endian float32 samples in Pa per channel).
Rerun the download command to resume with any completed files.

```sh
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
p=experiments/click-bandwidth
"$d/env/bin/python" -I "$p/pair.py" planted
"$d/env/bin/python" -I "$p/pair_inputs.py" "$d/data"
"$d/env/bin/python" -I "$p/pair.py" lock "$d/data" "$d/fft"
"$d/env/bin/python" -I "$p/pair.py" lock "$d/data" "$d/direct" --direct
diff -u "$p/references.csv" "$d/fft/references.csv"
diff -u "$p/screens.csv" "$d/fft/screens.csv"
diff -u "$d/fft/references.csv" "$d/direct/references.csv"
diff -u "$d/fft/screens.csv" "$d/direct/screens.csv"
"$d/env/bin/python" -I "$p/pair.py" score "$d/data" "$d/fft"
"$d/env/bin/python" -I "$p/pair.py" score "$d/data" "$d/direct" --direct
diff -u "$p/paired-results.csv" "$d/fft/paired-results.csv"
diff -u "$d/fft/paired-results.csv" "$d/direct/paired-results.csv"
diff -u "$d/fft/bands.csv" "$d/direct/bands.csv"
```

Expect a synthetic pair at −17 samples with 4 ms lag and rejection of
the shifted pair. Both runs should report `Gain +5.6438 pp, recovery
target on 0/4 dates`, four date omissions and `Target failed`. All
seven diffs should be empty. The direct calculation changes only the
autocorrelation arithmetic. It reproduced all matches and scores.

- [references.csv](references.csv) gives each Top sample from the file
  start, the signed offset to A, full-band lags on Top and A, and the
  signed location of the second Top pulse relative to the first selected
  peak. Times are in samples at 100 kHz. The final field identifies the
  first failed early-path screen or `early` if all passed. The
  [visual inspection](pair-plan.md#full-band-observations-before-scoring--23-december)
  is optional for replay and changes no decision.
- [screens.csv](screens.csv) accounts for each block through `matched`.
  The last four columns give shifted matches, full-band agreements,
  missing full-band A estimates and candidates for a common early path.
  Scoring requires byte-for-byte reproduction of both locked tables.
- The local `bands.csv` lists each pair's Top lag, two A estimates and
  their hit indicators. Blank lags count as misses. Group by UTC date,
  count each indicator and their product to check the two totals and
  `both` in [paired-results.csv](paired-results.csv). Subtract `both`
  from each hit count for the two kinds of unshared hits. The last six
  columns give subset sizes and hits in each band.

## Four synchronized hydrophones

[Plan and independent dates](array-plan.md) · [Rychen et al., S09](../../SOURCES.md#s09-whalesonic)

From the repository root, allow about 4.5 GB free for a separate
working directory. The four-channel run uses 16 ten-minute extracts.
The January control adds the speaker voltage, four pressure channels
and derived range and depths. The downloader uses curl for byte ranges
and verifies [the decoded inputs](array.sha256) before analysis.
It can resume from complete files.

```sh
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
p=experiments/click-bandwidth
py="$d/env/bin/python"
"$py" -I "$p/array_paths.py" --planted
"$py" -I "$p/array_inputs.py" "$d/data"
"$py" -I "$p/array_control.py" "$d/data" "$d/array-control.csv"
diff -u "$p/array-control.csv" "$d/array-control.csv"
"$py" -I "$p/array_paths.py" "$d/data" "$d/fft"
"$py" -I "$p/array_paths.py" "$d/data" "$d/direct" --direct
diff -u "$d/fft/arrivals.csv" "$d/direct/arrivals.csv"
diff -u "$d/fft/singles.csv" "$d/direct/singles.csv"
diff -u "$d/fft/array-screens.csv" "$d/direct/array-screens.csv"
diff -u "$p/array-screens.csv" "$d/fft/array-screens.csv"
"$py" -I "$p/array_score.py" "$d/data" "$d/fft"
"$py" -I "$p/array_score.py" "$d/data" "$d/direct" --direct
diff -u "$p/array-results.csv" "$d/fft/array-results.csv"
diff -u "$d/fft/array-results.csv" "$d/direct/array-results.csv"
diff -u "$d/fft/array-bands.csv" "$d/direct/array-bands.csv"
diff -u "$p/array-audit.csv" "$d/fft/array-audit.csv"
diff -u "$d/fft/array-audit.csv" "$d/direct/array-audit.csv"
```

The planted 4 ms pair with a 12.5 ms reflection passes. An equal-delay
copy fails. The [control](array-control.csv) gives 15/16 windows matching
both predicted arrival times on all four channels, with zero shifted
peaks. All diffs should be empty. Direct mode replaces FFT
autocorrelation and convolution-based echo normalization with explicit
products and norms. Filtering and decision rules are shared.

The local `arrivals.csv` has one row per Top/A opportunity. Sample
numbers start at zero in the original file. Lags, repeat locations,
offsets to the side sensors and echo gaps are in 10 µs samples. A blank
means unavailable. The stage is the first failed check, or `path` on
success. The reported echo gap starts at the earlier pulse. The local
`singles.csv` lists first arrivals with separate reflection evidence,
whether or not a reference lag exists. Both files must match the
[pre-score digests](array-lock.sha256) to unlock scoring. The visual
review described in the plan changes no decisions. The local
`array-bands.csv` gives every reduced-band estimate and miss.

Expect 788 Top/A matches and 11 single arrivals with reflection
evidence. Zero pairs pass all screens. The two-hydrophone replay prints
`all failed +1.8866 pp`. The primary test prints
`path inconclusive coverage, 0 eligible dates`. The
[audit](array-audit.csv) joins every passing single to its Top/A
opportunity when present. The last field indicates whether the Top
lag is within ten samples of the inverted copy. A blank indicates
no such opportunity. The audit has no effect on eligibility.

### Audit the earlier Norway recordings

The [full reduced-band decisions](previous-array/array-bands.csv) cover
all 1,707 Top/A matches. The [arrival screens](previous-array/arrivals.csv)
and [verified single arrivals](previous-array/singles.csv) are the
original locked outputs. To verify the locks from the repository root:

```sh
(cd experiments/click-bandwidth/previous-array && shasum -a 256 -c ../previous-array-lock.sha256)
```

In the bands table, sum `hit11` and `hit7` by date and take the mean of
the four within-date differences. Expect 1,016 and 914 hits and a
5.64-point mean gain. Join to the arrival screens by date and sample.
Stages `reflection` and `path` passed the direction checks. Only `path` also
passed the separate reflection check.

Use the same environment. This step needs another 3.84 GB if no
Top/A files are cached. Set `old` to a directory with the earlier
eight pressure files to reuse them. The additional channels are
hashed in [array.sha256](array.sha256). Top and A keep their
[original digests](pair.sha256).

```sh
old="$d/old"
"$py" -I "$p/array_inputs.py" "$old" --previous
"$py" -I "$p/array_paths.py" "$old" "$d/original" --previous
"$py" -I "$p/array_paths.py" "$old" "$d/recount" --previous --direct
diff -u "$d/original/arrivals.csv" "$d/recount/arrivals.csv"
diff -u "$d/original/singles.csv" "$d/recount/singles.csv"
diff -u "$d/original/array-screens.csv" "$d/recount/array-screens.csv"
diff -u "$p/previous-array-screens.csv" "$d/original/array-screens.csv"
"$py" -I "$p/array_score.py" "$old" "$d/original" --previous
"$py" -I "$p/array_score.py" "$old" "$d/recount" --previous --direct
diff -u "$p/previous-array-results.csv" "$d/original/array-results.csv"
diff -u "$d/original/array-results.csv" "$d/recount/array-results.csv"
diff -u "$d/original/array-bands.csv" "$d/recount/array-bands.csv"
diff -u "$p/previous-array-audit.csv" "$d/original/array-audit.csv"
diff -u "$d/original/array-audit.csv" "$d/recount/array-audit.csv"
"$py" -I "$p/pair.py" lock "$old" "$d/pair"
"$py" -I "$p/pair.py" score "$old" "$d/pair"
cut -d, -f1,2,4-8 "$d/original/array-bands.csv" > "$d/compare.csv"
diff -u "$d/pair/bands.csv" "$d/compare.csv"
```

The scorer checks each Top and A reference and offset against the
original table. Expect all diffs empty, including the last comparison
of every estimated lag and decision on the 1,707 original matches.
Expect 640 passing singles, 23 pairs with consistent direction and
one pair passing all checks. The full-band lags on that pair are
`[208, 503, 503, None]` in Top/A/B/C order. The path result is again
inconclusive. [Report and first misses](../../theories/current/click-bandwidth-array.md).
