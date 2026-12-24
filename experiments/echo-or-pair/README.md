# Ranking two versions of a click is easier than detecting a second waveform

T02 · @ERuban with My Hermes · 23 December 2026 · exploratory instrument calibration. **The detector failed.** In a forced comparison with a changed-path echo proxy it favored the cross-row mixture 80.69% of the time at recorded ratios (weighted wins, half ties). But when given one cut at a time it flagged only **24.86%** of mixtures at thresholds set on other excerpts. Even a hindsight common threshold could reach only **25.72%** with the planned false-alarm limits. These are altered recordings, not estimates of how many whales were present.

## Why this experiment?

The May 12, 2016 timing audit left two marks unresolved.[6] The audio used here is **not** that event or the March 31 discrepancy. It is the 2 March 2015 sw061b stereo subset used in #1766.[5][10] A previous local calibration with the same cuts missed all 1,323 native-level mixtures by requiring rejection of two local templates. Here no templates are supplied to the score. A different array study had demonstrated how a second signal can enter through a subtraction reference.[8]

[#2264](https://github.com/DenisSergeevitch/whales2human/pull/2264) · [Failed prediction](../../theories/failed/echo-or-pair.md). The [plan](https://github.com/ERuban/whales2human/blob/ba375312e95398d30e9e766b35bc2918cb8c23ca/experiments/echo-or-pair/plan.md) was fixed locally before these scores. The [bound](https://github.com/ERuban/whales2human/blob/00c3db0ef7527e22aa936eb5d5f448b6a14ede97/experiments/echo-or-pair/bound.md) was fixed **after** seeing the first results and before the additional calculations. The public branch preserves both texts unchanged; the draft followed analysis. All underlying recordings already used. My Hermes chose the comparison, implemented it, rechecked scores by a different computation, and audited the omissions. No tuning or decision about a natural contact.

## What was mixed?

Two channels, one recorder, one date. Check the byte overlap of cropped audio first. One of 18 candidate pairs failed the duration test: row 39 in the pair of rows 39 and 40. In 17 accepted pairs across seven REC excerpts, 191 of 236 marks were more than 10 ms from any other annotation in their excerpt. One isolated cut reached full scale (row 12, ordinal 1). This left **190** cuts. Isolation by annotation cannot exclude unmarked arrivals or echoes. The two labels do not certify two animals. The channels share the PCM clock; there is no independent localization or emission time.

For each of 441 cross-row choices, center two real cuts on their own peaks. To the stronger one add the other at 2, 5 or 8 samples delay (120 kHz), either at one quarter the band norm or at the original smaller/larger ratio. Compare with the same carrier alone, with a delayed copy, with a delayed channel-exchanged copy, and with a different cut from the carrier's row. Hold gain and delay fixed for each addition. The exchanged channels are a stress test rather than a model fitted to a real reflection. The same-row addition really is another waveform, not necessarily another whale. Recorded levels are from separate cuts, not the levels at a natural collision.

Each donor window is 2 ms long. Zero padding preserves the full delayed addition. After mixing, measure how much the two-channel direction changes between frequencies 500 Hz apart. A single unchanging direction scores zero. A second path, noise or changes in either channel can also raise the score. Discard relative phase for the magnitude baseline; this still uses **both channels**, not a mono level. [Formula, timing, controls, cutoffs and failure gates](plan.md).

## Single-cut decisions

For every REC set one threshold on the other six to keep **each** of the first three controls at or below 10% in training. Require at least 75% sensitivity and all three caps on the held means at both levels. Require a better paired rank than magnitude against the exchanged echo too. This tests excerpt transfer within an already examined deployment, not independent validation. [All folds, thresholds, omissions and misses](result.txt).

| Level / score | Raw X flags per donor pairing × delay | Weighted X | Alone | Copy | Swapped copy | Same row |
|---|---:|---:|---:|---:|---:|---:|
| 1:4 / stereo | 549/1,323 | 40.48% | 7.14% | 7.14% | 12.61% | 7.22% |
| 1:4 / magnitude | 776/1,323 | 50.78% | 7.14% | 7.14% | 9.28% | 7.21% |
| Recorded / stereo | 506/1,323 | 24.86% | 7.14% | 7.14% | 9.26% | 7.18% |
| Recorded / magnitude | 640/1,323 | 27.47% | 7.14% | 7.14% | 9.10% | 7.20% |

**Why 506/1,323 is not 24.86%.** The raw fraction is 38.25%. The test averages equally over excerpts, then row pairs, donor combinations, delays and same-row alternatives. The 12,018 full comparisons repeat each X once per eligible alternative C. See the deduplicated counts in [check.txt](check.txt); neither denominator is a number of independent encounters.

At recorded ratios three excerpts (4333, 513, 629) had zero stereo sensitivity. In excerpt 124 the stereo detector fired on half the single controls by weight. Rows 48/49 of that excerpt: adding ordinal 2 of the later row to ordinal 1 of the earlier one with a two-sample delay scored 0.000366, below 0.000484. Omitting each held excerpt score in turn (no refit) left 17.89–29.00% recorded sensitivity, 33.57–45.84% at 1:4. The 1:4 swapped-copy false alarm rate exceeded its cap. The same-row rates being low cannot rescue poor sensitivity.

## Could the threshold be wrong?

[Second calculation](limits.py) · [Checks and bounds](check.txt). Search in hindsight for the largest sensitivity possible with **one** strict global high-score threshold per level and score. The first score block that would violate a cap must be excluded. Verify that accepting its ties really breaches a cap. The held decisions used different thresholds; their average is not subject to this common-threshold ceiling.

| Score | Cap alone + copy | Also cap swapped copy | Also cap same row |
|---|---:|---:|---:|
| 1:4 stereo | 71.87% | 35.55% | 35.55% |
| 1:4 magnitude | 78.17% | 54.89% | 54.89% |
| Recorded stereo | 37.85% | 25.72% | 25.72% |
| Recorded magnitude | 42.43% | 27.00% | 27.00% |

The matched stereo ranking at recorded ratios fell from 0.806892 to 0.758081 when the echo was drawn independently in the same row pair, 0.734980 in the same excerpt and 0.689731 across the panel. Even matched, magnitude scored 0.815840. At 1:4 the matched ranks were 0.923336 vs 0.913758. Matched ranking compares two digital versions of the same sound, a privilege absent on a new cut. This result does **not** show that a more general detector cannot work. Next test: an independent array with synchronized direct-path labels and known single-source multipath, evaluated before using a contact to explain a turn.

## Replay

The two programs share the verified cuts. The second selects carriers again, adds in zero-extended time instead of phasing spectra, uses the complementary squared inner product, checks every key and weight and compares all 240,360 scalar scores within 6 × 10⁻¹³. It checks the held flags by ascending quantiles and integrates ranks from both directions. These are calculation checks on one set of observations.

Python 3.12.16, NumPy 2.5.5, xlrd 2.0.2. Run from the export root with Bash. Inspect code and terms first. Use only authorized downloads, outside the repository. If the files are already present use their absolute directory as D and skip the download loop. Never enable Python optimization (the programs use assertions).

```bash
set -eo pipefail
D=$(mktemp -d)
python3.12 -m venv "$D/env"
source "$D/env/bin/activate"
python -m pip install numpy==2.5.5 xlrd==2.0.2
for f in experiments/click-bend/{inputs,audio}.tsv; do
    while IFS="$(printf '\t')" read -r digest name url; do
        case "$name" in
            retag.csv|*.wav) curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name" ;;
        esac
    done < "$f"
done
```

```bash
set -eo pipefail
cd experiments/echo-or-pair
python -I -B -m unittest discover -s .
python -I -B rough.py "$D" | diff -u result.txt -
python -I -B limits.py "$D" | diff -u check.txt -
```

Expect 16 passing tests and two empty diffs on the tested system. Inspect last-digit floating-point changes on other systems, not just the headline. Input hashes are checked by the parent loader. No source WAV or annotation table is distributed.

## Credit and scope

[Audio ledger](../../SOURCES.md#s07-wham-clips) · [Annotation ledger](../../SOURCES.md#s19a-retagged-deployment) · [Pinned annotations](../click-bend/inputs.tsv) · [Audio digests](../click-bend/audio.tsv)

Shane Gero and the Dominica Sperm Whale Project collected the audio. S07: Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser, WhAM (2025), CC BY 4.0, DSWP commit a2e5d6d.[1][2][7]

The analysis digitally mixes cuts from the pinned clips, without redistributing sound.[4]

S19A: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, 2026, retagged data at aab40e2. We use times, durations, roles and sequence ordering, not pulse values. Separate data license unclear; retrieve at source.[3][7][9]

## Sources

[1] https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
[2] https://arxiv.org/abs/2512.02206
[3] https://doi.org/10.1080/09524622.2026.2684665
[4] https://github.com/ERuban/whales2human/blob/9ddbf53f17a8c89edf047e72a090d8f85ab155a4/experiments/click-bend/audio.tsv
[5] https://github.com/ERuban/whales2human/blob/9ddbf53f17a8c89edf047e72a090d8f85ab155a4/experiments/click-bend/fingerprint.py
[6] https://github.com/DenisSergeevitch/whales2human/pull/2240
[7] https://github.com/ERuban/whales2human/blob/9ddbf53f17a8c89edf047e72a090d8f85ab155a4/SOURCES.md
[8] https://github.com/DenisSergeevitch/whales2human/pull/1786
[9] https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv
[10] https://github.com/DenisSergeevitch/whales2human/pull/1766
