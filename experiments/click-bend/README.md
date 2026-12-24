# Two voices agree on each recorder and disagree across recorders

**A warning about a measurement, not a translation.** A late click from one annotated voice did not reliably improve the timing forecast for another. Looking into an unexpected spike of nearly simultaneous marks revealed a more useful problem. The two rows can agree exactly about the spacing of pulses *inside* a click, even though a second recorder gives both a very different value. Do not count agreement at a shared mark as two independent measurements of a whale's pulse spacing [6] [7].

T02 · Local exploratory follow-up by @ERuban with My Hermes. The agent chose the contrast, wrote both calculations and checked the results. Previously used recordings. No change proposed to the discovery table or progress score. For the broader question see Pulse views [93]. That case involved differences **between calls**. Here the anomaly is confined to the two marked clicks at the intersection of two overlapping calls.

> **Correction, 23 December 2026 · @ERuban · [#2240](https://github.com/DenisSergeevitch/whales2human/pull/2240).** Items 3 and 5 below retain the original positive-only counts for replay. `65535` meant missing, not measured. [Corrected counts and source check](../contact-35/README.md): in main, 35/35 vs 1/30, not 37/37 vs 4/33. Across disjoint pairs 124/126 agree, 45 uniquely; 62 masked attempts, the same eight links, no clean split. Neither the timing forecast nor the March example changes.

## A checkable counterexample

S19A, 31 March 2015 off Dominica. Count the CSV header as line 1. Read `TsTo` plus successive `ICI` values in seconds. Read `IPI4` on the earlier row and `IPI2` on the later one in milliseconds. An inter-click interval is not an inter-pulse interval.

| Tag | Lines | Start separation | Later click 2 minus earlier click 4 | Earlier IPI4 | Later IPI2 |
|---|---|---:|---:|---:|---:|
| sw090a | 2203, 2204 | 651.700 ms | −28.9 µs | 1.0666667 ms | 1.0666667 ms |
| sw090b | 2490, 2491 | 651.700 ms | −7.8 µs | 3.4666667 ms | 3.4666667 ms |

The small signed lags are arithmetic on printed times, **not** known physical delays. Both records are consistent with very close arrival marks. Only this pairing of indices matches in each of the two 5×5 tables of IPI values. The later call starts after the earlier one but its second mark arrives just before the fourth mark of the earlier call in the printed data.

**Why suspect the same calls?** We hid those two ordinal positions, matched the rest using timing only, and checked other rows for a common offset. This was the only eligible second pair even doubling both tolerances. Another 139 distinct target rows supported the clock window. Independently searching *each* four-mark pattern across all 243 five-click rows on sw090b, ignoring role, neighborhood, absolute start and the other call, gives the same best matches. The ranges of the implied offsets were 0.1409 and 0.1776 ms. Runners-up: 5.4500 and 8.4026 ms. After unmasking, all eight inter-click gaps differ by at most 0.0972 ms across tags [6]. This timing agreement does not prove caller identities.

**What changes?** At **both** masked positions the measured IPI difference between tags is 2.4000 ms. At the eight other corresponding positions it is at most 0.0750 ms. A single clock-rate multiplier cannot explain a factor of 3.25 in IPI when corresponding inter-click gap ratios span 0.999758–1.000059. If the two values were estimates of one invariant spacing, at least one would miss by at least 1.2 ms. This bound is conditional on that interpretation. We cannot say which peak is correct or whether separate sources contributed, and no stereo audio from this particular case was tested. Different propagation paths, blended clicks, a shared pick, mistaken row alignment or transcription remain possible.

This example was **selected after looking**. The extra dates were new to this particular comparison, not fresh field data. The example comes from sw090, deliberately omitted from the original forecast, so it cannot by itself account for any of the scores. It is not an estimate of frequency. See [all links](views.txt), [position check](position.txt), [independent search](recount.txt).

## What failed before that observation

1. **In-gap timing** ([plan](plan.md) `96cec52d6`, [results](result.txt)). Unlike #1513 [82], wait for A to click *inside B's current gap*. At that instant, how late is A relative to its own history? Add one quarter of the surprise, up to ±5 ms, to a prediction from B's history. Both estimates match the known elapsed part of the gap to early examples. This asks only about timing **conditional on a further mark in B within 600 ms**, not silence or whether it continues. We used 2,157 early source rows. All groups were previously studied; assignments are local labels. Activity, movement and shared context are not fully controlled. The two possible directions at different times can involve the same calls. This is a prediction in the annotation clock, not a live listener test. See also #1753 [85].

| Panel | Trigger / unsupported / no target | Scored | Better / worse | Own clock MAE | With A | Gain |
|---|---:|---:|---:|---:|---:|---:|
| S01 later | 356 / 0 / 85 | 271 | 152 / 119 | 14.80681 | 14.76496 | +0.04185 ms |
| S19A replacement | 346 / 0 / 82 | 264 | 150 / 114 | 17.61583 | 17.42457 | +0.19125 ms |
| S04 May | 71 / 1 / 21 | 49 | 19 / 30 | 48.73189 | 50.14949 | −1.41760 ms |

The 271 main scores use 86 distinct pairs, 143 recipient rows, 22 excerpts and six deployment dates, with 133 and 134 combined. Errors average within block then across blocks. Gains by block in ms: −0.60958, +0.56308, +0.04867, −0.61496, +0.82205. Omit one: −0.15320 to +0.20605. Repeating the previous interval cost 33.11610 ms, reversing the correction 15.42383 ms. A simple age-zero prefix model clipped to the feasible horizon was **better**, 14.51032 ms. Among 214 movable scores the observed gain was 0.15081 vs 0.09086 after rotation. Dropping close copies left +0.04020; requiring more than 20 ms until B's mark left −0.07367. May gains were −0.61268 and −2.22252 ms. Example miss: S01 lines 3760→3761, B after click 2, observed gap 356.516 ms, baseline 369.558 ms, corrected 374.558 ms. **Unresolved by the frozen rule**, well below the +0.5 ms target and failed transfer. Not proof of no response.

2. **No central notch.** In S01 development and main the <2 ms cross-mark counts were 111 and 38, against means 17.75 and 8.25 for adjacent equal-width bands to 10 ms. Interior-only: 47 vs 8.25 and 21 vs 3.25. May is sparse and the main flank count also missed the planned minimum. This is an excess, not the predicted deficit. #451 projected collisions [87]; #457 and #1503 already examined coincident marks [88] [89].

3. **Post-score fingerprint** ([plan](fingerprint-plan.md) `3c125cad5`, [results](fingerprint.txt)). In S19A main, 37/37 cross-role mark pairs at <100 µs had exactly equal positive IPIs; in the 2–<10 ms band, 4/33. Other positions in the same second rows give 4.76 expected matches for the 37, a descriptive contrast, not a randomization p-value. In S01 excluding only 27 scores where the future mark is <2 ms from an A mark leaves −0.11055 ms. Excluding entire suspect pairs instead leaves **+0.09726** on 198 scores. These retrospective screens change composition, so the near marks alone cannot be blamed for the score.

4. **The literal same-sample explanation did not hold.** On a different date, sw061b, match S19A lines 2–219 to S07 stereo crops under the published sequence and margin assumptions [90] [91]. Verified 36 files [92] [95]. In 17/18 crop pairs the strict duration and exact PCM overlap checks gave a unique offset; the other pair missed the one-frame length gate by 0.000000000024 frame. Using rounded length there gives a separation of −1,141 frames and changes no exact coincidence. In the eight <100 µs comparisons (five row pairs), all eight IPIs matched, but inferred nominal addresses were **2–8 frames apart**, not identical. No exact matches under ±1 frame either. Three of the eight involve one cluster in line 110 with sub-sample gaps; only lines 11/12 remain in the stricter row-disjoint subset. Do not interpret close tabular marks as proof of two resolved arrivals. The S07 clips cannot validate sw090.

5. **Masked recorder test** ([plan](view-plan.md) `658808f6a`, [results](views.txt)). One closest <100 µs contact per valid pair, no shared rows within an excerpt, complete calls of at least four clicks and all positive IPIs. S19A exact equalities: development 81/83, main 29/29, extra 21/21. Comparing all other index combinations within each pair gives expected counts 4.49, 3.21, 1.07 respectively. In 47/133 pairs **only** the contact had an exact equality. This is a diagnostic of the measurement process, not 133 independent whales or a chance model for communication. The count is concentrated, including 54 pairs from sw061b alone.

Of 64 source-pair × alternative-tag attempts, 56 had no candidate and eight had one with clock support. **Zero clean splits.** In two the apparent separation exceeded 2 ms but one hidden timestamp missed by 12.506 or 9.567 ms, too large for the rule. The highlighted example stayed close on both views. [Final diagnostic](local-check.md) `4e962fcef` tests how local the IPI change was; [all eight](position.txt) are shown without selecting on validation. No thresholds were changed to rescue the failures. Next decisive evidence: independently pick the two arrivals blind in synchronized audio at the matched positions, or report them as unresolved. A downstream forecast should test sensitivity to treating shared measurements as missing, not use agreement there as independent identity evidence.

## Replay

From this directory, Python 3.12.16 and xlrd 2.0.2. Supply existing files in the listed layout or use the shell commands below. Raw data are not included. Inputs are SHA-256 checked before analysis. The samples can be fetched separately after verifying the computed list. No manual peak choices.

```sh
set -eu
python -m pip install xlrd==2.0.2
D=$(mktemp -d)
mkdir -p "$D/may" "$D/stereo"
fetch() {
  while IFS="$(printf '\t')" read -r hash name url; do
    curl --proto '=https' -fsSL --retry 2 "$url" -o "$2/$name"
  done < "$1"
}
fetch inputs.tsv "$D"
python -I fingerprint.py "$D" --list > "$D/audio.tsv"
diff -u audio.tsv "$D/audio.tsv"
fetch audio.tsv "$D/stereo"
for f in test_*.py; do python -I "$f"; done
python -I bend.py "$D" > "$D/result.txt"
python -I fingerprint.py "$D" "$D/stereo" > "$D/fingerprint.txt"
python -I views.py "$D" "$D/stereo" > "$D/views.txt"
python -I position.py "$D" "$D/stereo" > "$D/position.txt"
python -I recount.py "$D" > "$D/recount.txt"
for f in result fingerprint views position recount; do diff -u "$f.txt" "$D/$f.txt"; done
```

`recount.py` reconstructs interruptions in a different order (trigger first, not target gap first), rebuilds both baselines from CSV or workbook rows, checks issued prefixes against cropped input and all trigger sets against a second enumeration, and compares every scored baseline and corrected error. It separately checks counts and the masked single-row ranks. `position.py` verifies the 64 recorded attempts directly using unrounded decimals. These calculations check reproducibility, not biological replication. Files with `plan` in the name and `local-check.md` preserve the sequence of decisions; revision IDs refer to the original local research history.

## Credit and scope

* S01: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, *Contextual and combinatorial structure in sperm whale vocalisations* (2024), Project CETI and the Dominica Sperm Whale Project (DSWP). DSWP fieldwork and annotations. Pinned dialogue rows, starts, role labels and inter-click gaps. Zenodo release CC BY 4.0; no separate redistribution assumption for this CSV[1][4][5].
* S19A: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, *Exploring statistical relations between coda sequences of Dominica sperm whale pairs* (2026), retagged DSWP data. Onsets, role labels, click intervals and per-click IPI values. Repository and README terms differ; dataset rights unclear[6][7]. S01 and S19A share dates and animals may recur[8][9].
* S04: Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, *Automatic detection and annotation of eastern Caribbean sperm whale codas* (2025). DSWP fieldwork, CETI and Mevorach annotations, Gubnitsky processing. Twelve worksheets, first tab, binary role and absolute click times. Exclude disputed sw143a clip 8. Do not extend article terms to files with unclear rights[2][3][9].
* S07: Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser, *WhAM* (2025), DSWP audio, CC BY 4.0. 36 stereo crops from commit a2e5d6d; offsets by byte agreement. The original stereo digest ledger is copied unchanged from #914 [91] [92] [95].
* Encounter register [94]. One view per panel, same source records can recur across panels. All links and data owners retain their original terms. No input audio or source rows are redistributed.

## Sources

[1] https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv — Sharma et al. · Project CETI / DSWP, annotated dialogues
[2] https://doi.org/10.1038/s41598-025-97009-z — Gubnitsky et al. 2025 · study
[3] https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K — Gubnitsky et al. · Haifa annotations
[4] https://doi.org/10.1038/s41467-024-47221-8 — Sharma et al. 2024 · study
[5] https://zenodo.org/records/10817697 — Project CETI · data release and terms
[6] https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv — Assayag et al. · S19A retagged DSWP annotations
[7] https://doi.org/10.1080/09524622.2026.2684665 — Assayag, Gero, Paradise & Diamant · Bioacoustics 2026
[8] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/experiments/galapagos-ocean/extensions/dominica/deployments.csv — Deployment-to-date key
[9] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/SOURCES.md — whales2human source and overlap ledger
[82] https://github.com/DenisSergeevitch/whales2human/pull/1513
[85] https://github.com/DenisSergeevitch/whales2human/pull/1753
[87] https://github.com/DenisSergeevitch/whales2human/pull/451
[88] https://github.com/DenisSergeevitch/whales2human/pull/457
[89] https://github.com/DenisSergeevitch/whales2human/pull/1503
[90] https://github.com/DenisSergeevitch/whales2human/pull/748
[91] https://github.com/DenisSergeevitch/whales2human/pull/914
[92] https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
[93] https://github.com/DenisSergeevitch/whales2human/blob/4791707f907cf4506755868ce81a67587ca6e10d/discoveries/pulse-views.md
[94] https://github.com/DenisSergeevitch/whales2human/blob/4791707f907cf4506755868ce81a67587ca6e10d/tools/encounters.csv
[95] https://github.com/DenisSergeevitch/whales2human/blob/4791707f907cf4506755868ce81a67587ca6e10d/experiments/stereo-caller-label.sha256
