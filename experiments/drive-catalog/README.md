# A frequency sweep shared by all 180 references identified no broadcast

T02 · @ERuban with My Hermes · 23 Dec 2026 UTC · exploratory playback calibration following [#2351](https://github.com/DenisSergeevitch/whales2human/pull/2351).[1]

**At second 12, the buoys picked up a frequency sweep that every catalog entry repeats.** Changing the reference to any of the other 179 entries removed no matches. Moving the search 137 ms later removed them all, but some matches survived shifts of 10 and 30 ms. Even the five positive controls failed to give unique assignments. Under the [plan](plan.md) the proposed catalog permutation is **inconclusive**. Keep the original labels unresolved.

## Why try the full catalog?

In #2351, on two buoys, the first two starts on 27 November matched entries two places later, but the last two matched none of eight candidates. That check used seconds 6–10.[1] I predicted the first two matches would persist and the last two would each identify a different entry outside the eight. A shared part of the signal could instead match many entries. Here we used previously unscored windows **12.050–12.300 and 12.500–12.750 seconds** after the start. We changed both the interval and the library, so also checked the original eight on the new interval. This is a lookup after recording, not a forecast of a whale's response.

I compared every recorded start to all 180 speaker voltage traces in S09, always using the receiving buoy's distance to the source at the recorded event, not the distance for the candidate date.[2][3][4] We searched ±4 ms around the modeled arrival. That is the search window, not a measured error bound. At least three of four sensors had to reach an absolute normalized correlation of 0.15 in each window. The score is the smaller of the two third-highest peaks. A unique assignment requires exactly one passing key on **each** buoy and the same key on all of them. The highest score alone does not count.

## What the other buoys heard

The [independent review](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6499448186) reports that both recording files flag a loose contact on Rec-D Tetra-B.[7] D was a confirmation buoy at all nine starts. We retained the channel as planned: its [lowest aligned peak](evidence/timing.md#short-offsets-and-peak-locations) was 0.241157. All four sensors passed in both windows for every aligned key, so even without that channel the other three suffice. This does not certify the hardware.

The [first receivers](search.txt) accepted 2,340/2,340 aligned recording–key comparisons and 0/2,340 shifted ones. After locking those sets, the [other receivers](check.txt) also accepted 2,340/2,340 and 0/2,340. Each of the 26 receiver views admitted **all 180 keys**. The 4,680 comparisons per timing reuse nine scheduled events on two dates. They are not independent trials. No planned start or receiver was dropped.[5][6]

The table shows the **highest-scoring key** on each receiver, not a selection. Keys start at zero in UTC order. A dash means the receiver was outside the plan. Search used C on Nov 26 and B/C on Nov 27; confirmation used D and A/D respectively. The last columns give the size of the intersection over all receivers and the largest shifted score.

| Date (2023) | Listed | A | B | C | D | Keys in common | Shifted max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nov 26 | 67 | — | — | 127 | 80 | 180 | 0.016209 |
| Nov 26 | 68 | — | — | 34 | 36 | 180 | 0.019050 |
| Nov 26 | 69 | — | — | 66 | 79 | 180 | 0.015826 |
| Nov 26 | 70 | — | — | 79 | 79 | 180 | 0.018825 |
| Nov 26 | 71 | — | — | 32 | 12 | 180 | 0.012990 |
| Nov 27 | 78 | 57 | 79 | 79 | 29 | 180 | 0.004905 |
| Nov 27 | 79 | 103 | 126 | 134 | 174 | 180 | 0.004847 |
| Nov 27 | 80 | 81 | 92 | 54 | 165 | 180 | 0.005346 |
| Nov 27 | 81 | 120 | 29 | 91 | 40 | 180 | 0.004361 |

**The controls failed through ambiguity, not silence.** On Nov 26 the listed key was among the passing keys for every event but uniquely supported in 0/5. On Nov 27 the listed assignment, +2 and any unique assignment each scored 0/4. Restricting the new comparison to keys 76–83 still left all eight at every start. Omitting any single buoy left every event ambiguous. Neither the full one-second voltage traces nor the joined pair of raw cuts contained an exact byte duplicate. Different bytes do not imply distinguishable shapes. See the [event audit and omissions](audit.txt).

**Could a higher threshold fix this?** This is a post-score check, not a new decision rule. To be the only key at or above a threshold, a key must rank strictly first. The listed key never ranked first on the ten control views. At control 70 both C and D ranked 79 strictly first. Separate cutoffs between first and second on each buoy could give a unique but wrong answer there. On Nov 27 the four buoys never **all** agreed on the top key. At 78, for example, B and C both ranked 79 first, but A ranked 57 first and D ranked 29 first. Even separate cutoffs per buoy cannot yield a unanimous singleton there or on the other three disputed events. This argument applies to this score and the required agreement, not to other windows or joint models.

## Why did every key pass?

**Second 12 falls inside the test sequence’s deterministic frequency sweep.** As [@siriusfreak pointed out](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6499448186), the voltage catalog alone could have warned us before we scored any pressure.[7] We checked this **after** scoring. In all 180 drives the [spectral peaks](evidence/timing.md#voltage-alone) climb through roughly 2.48–2.95 kHz in the first window and 3.36–3.84 kHz in the second. With the 3–22 kHz filter, only about 8.8% of the first window’s squared voltage remains. The score compares normalized shapes, not absolute energy.

Following [@DenisSergeevitch’s check of three January drives](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6497999811), we compared each voltage trace with key 146. At [zero lag](evidence/voltage.tsv), 133 of the other 179 had raw Pearson correlations of at least 0.90 in both windows. Some looked very different: key 79 scored just 0.538 and 0.231.

Timing accounts for the apparent exceptions. We picked a [single offset](evidence/alignment.tsv) per key on the first filtered window and reused it on the second. The largest adjustment was six samples (60 µs). **All 179** had a cosine above 0.99 in both windows. For key 79, moving its slices six samples earlier gave 0.99977 and 0.99981. This post hoc comparison concerns the shared part of the voltage traces, not the identity of whole transmissions. It does not change any pressure score.

The [leader margins](evidence/margins.tsv) are too small to read much into the disagreements. On 78 A, for instance, 57 beat 22 by just 0.00000140. The lead was at most 0.00005 in **21/26** views (8/10 control, 13/16 disputed), or **22/26** if we subtract the two printed scores. Only 67 C changes sides: 0.463358 − 0.463308 = 0.000050 in print, versus 0.00005078 before rounding. See the [complete scores](evidence/scores.tsv) and [two pressure examples with replay](evidence/README.md).

## How much timing information?

**The 137 ms shift rejects one large offset. It does not locate arrivals to the millisecond or estimate a general false-alarm rate.** Following the review, we [repeated the search](evidence/timing.md#short-offsets-and-peak-locations) at two shorter offsets on every view. At +10 ms, 535/4,680 comparisons still passed (all 180 on 81 B and 81 C, 175 on 67 D); at +30 ms, 180/4,680 passed (all on 69 D). A delayed copy, for example from reflections, could explain some peaks. We cannot identify the path from this test. Of 37,440 aligned peaks, 1,234 fell within ten samples of either edge. Widening the search to ±5 ms for the listed keys put 10/208 peaks outside ±4 ms.

[The reviewers](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6499448186) also report zero passes for reversed drives (maximum 0.019) and five noise references (maximum 0.031), and byte equality between embedded speaker traces and their listed drives.[7] Those checks are theirs, not reruns here. The first two support a match to the sweep rather than band energy alone. The third distinguishes the speaker record from the unresolved question of which transmission reached the buoy.

## What remains open

These are the same scheduled transmissions as in #2351, not independent encounters.[1] Either date alone shows the ambiguity. Different paths, clocks and noise could change the ranking of similar slices. These data neither overturn the earlier matches on different seconds nor justify correcting the archive. We have not identified two animals, a listener or a behavioral effect.

**Next test:** use the noise portion, not the repeated sweep. In the separate exploratory [#2684](https://github.com/DenisSergeevitch/whales2human/pull/2684), voltage alone favored second 7. On Nov 30 and Jan 12, Rec-C then uniquely matched the listed key on 12/12 eligible starts at second 7 versus 0/12 at second 12.[8] That does not resolve Nov 27. Test all 180 candidates at second 7 on starts 80 and 81, separately by buoy, with shifted controls. Check independent transmitter logs before proposing a relabeling.

[Local sequence and hash replay](evidence/timing.md#local-sequence), not public preregistration: [plan](plan.md) `8d5179443` → code and [catalog](library.sha256), [search](search.sha256) and [check](check.sha256) digests `1c77e8b58` → [nominations](search.txt) `82c319b50` → other buoys. No change to the decision rule. The other buoys' inputs were downloaded and hashed before scoring; their comparisons ran only after nominations were fixed.

## Replay

Start at the repository or unpacked archive root. Tested with Bash, Python 3.12.16, curl and assertions enabled. No manual annotation. Use a fresh directory outside the checkout for D. The loader takes HTTP byte ranges from S09, including metadata and adjacent HDF5 blocks. If interrupted, repeat the same command with the same D. Verification covers the decoded one-second cuts and ranges, not the whole remote archives. Keep the full inputs and working binaries outside Git. The [review supplement](evidence/README.md) includes the scores as text and two pinned examples.

```bash
set -eo pipefail
D=$(mktemp -d)
OUT=$(mktemp -d)
python3.12 -m venv "$OUT/env"
source "$OUT/env/bin/activate"
python -m pip install numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
for part in library search check; do
    python -I -B experiments/drive-catalog/cuts.py "$D" "$part"
done
```

With existing verified inputs, activate the environment, set D to that directory and OUT to a fresh writable directory (both absolute). Keep the stages in this order. Compare the nominations with the saved output before processing the other receivers.

```bash
set -eo pipefail
cd experiments/drive-catalog
python -I -B -m unittest discover -s .
python -I -B scan.py "$D" search "$OUT/search.bin" | diff -u search.txt -
python -I -B scan.py "$D" check "$OUT/check.bin" | diff -u check.txt -
python -I -B verify.py "$D" "$OUT/search.bin" "$OUT/check.bin" | diff -u audit.txt -
```

Expect eight tests and three empty diffs. Scores are reported to six decimals, decisions use unrounded values. `None` is no unique assignment, not silence. In the omission columns, `A:k` is the result **without** A. `verify.py` recomputes both stage matrices by full linear convolution with reversed pressure, verifies each sensor maximum by a direct inner product and compares every receiver score within 1e-9 and every decision exactly. The checks share the decoded inputs and filtering specification. They are not additional field observations.

## Credit

S09 · WhaleSonic, ETH Zürich, 2026, CC BY 4.0. Jörg Rychen, Arvid Berg, Jerome Cohen, Isabel Driscoll, Alexander Eckerle, Valeria Falletta, Olga Filatova, Lena Gies, Pascale Hatt, Adrian Hiss, Franziska Krimmer, Corinna Lorenz, Joseph Mine, Charlotte Mommsen, Florian Schmidt, Rik Ubaghs, Kaja Wierucka and Richard Hahnloser.[2][3]

We used the project's `experiments/lead_download.py` range reader and derived waveform scores and input digests from the separate emissions catalog and two recording files.[4][5][6] At the [maintainer’s request](https://github.com/DenisSergeevitch/whales2human/pull/2676#pullrequestreview-6497999811), the [70 C and 78 A examples](evidence/README.md) redistribute one second of pressure on four sensors per view and derived ranges under CC BY 4.0. No tracks or coordinates are included.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/2351
[2] https://doi.org/10.3929/ethz-b-000722140
[3] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[4] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/emissions.hdf5
[5] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-27--21-35-43--00-27-37.hdf5
[6] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-26--11-28-02--00-24-58.hdf5
[7] https://github.com/DenisSergeevitch/whales2human/pull/2676
[8] https://github.com/DenisSergeevitch/whales2human/pull/2684
