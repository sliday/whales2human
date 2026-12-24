# Can the same call change sides when we switch recorders?

T02 prerequisite · 23 December 2026 · @ERuban with My Hermes · exploratory negative result and a post-score calibration bound. No discovery or progress change proposed.

**Keep two examples A and B fixed. Which is the third series X closer to?** When only the pulse reading of X came from a second recorder, **23 of 174** two-way choices changed. These were **13 of 93** distinct candidate links; ten changed in both directions. Even a calibration given all the desired answers cannot recover more than **159 of 174** original choices strictly if it preserves the order of measurements within each directed recorder pair. This failure applies to **S19A’s published readings**. Ten links with a short reading account for 19 of the 23 changes; [without them](#replaying-the-review-23-december-post-hoc) the calibration ceiling reaches 155/155 post hoc.

The task is **retrospective attribution**, not forecasting a reply. We need to know which series belong together before we can interpret an apparent exchange. No animal was located by this test. The references are local annotation roles. S01 speaker assignment itself drew on acoustic features including pulse intervals [3]. Agreement with these labels is not an independent test of identity.

## What was fixed when

Local Git history, not a public preregistration. The recordings and earlier results were familiar. See [plan](plan.md) (`fc34bc442`, before A/B/X scores), [calibration challenge](challenge.md) (`ea728632b`, after saving scores), [May transfer](transfer.md) (`a8c6fccc7`, after calibration, before May scores), [level shortcut](shortcut.md) (`0dab6ba98`, after May scores). The base was `ef49090507958d655e957c5d23101dbd4205506e`. Hashes of the earlier reports are recorded in the follow-ups. The decisions to test short readings, an oracle, extra joins, a hybrid rule, then an alternative year and finally one-bit and donor controls were **not** part of the first test.

Prior work examined wearer averages and names [6][7][12]. We adapt the clock matching approach [8] and compare to local role changes [9][10]. Related analyses examined within-call fingerprints and recorder disagreement [11][13]. The audio audit [14] found errors in published pulse intervals; other work examined level or delay [15]. Bøttcher et al. discuss aspects of within-individual IPI variation [5]. The contrast here holds **both original templates and the target label** fixed. It neither equates role numbers across tags nor attributes disagreements to instrument hardware.

## Primary: match by pulse interval across receivers

A coda is a series of clicks. ICI measures gaps **between** clicks. IPI here is a reported interval between pulses **inside** a click. For three consecutive starts A,B,X in one excerpt, with different annotated roles for A and B, choose the closer median of the first three IPIs. The timing rival uses the distance between pairs of opening ICIs. It stays on the original recorder. Neither classifier reads X's role. Count and full gap sequences for matching recordings, annotation availability, and the definition of the cohort are retrospective. [Exact gates](plan.md) · [source revisions](inputs.tsv) · [counts and exceptions](scores.txt).

Of 3,840 S01 rows, 2,701 had usable first-three S19A measurements by exact join. Of 1,568 structurally eligible triples, 549 lacked a local measurement. Of 1,019 left, 841 had no X link, two lacked the alternate reading and 176 were paired. The clock and interval screen found 335 candidate links across all series, not all eligible queries. The 176 decisions cover 94 X links; two answers were neither A nor B and were reserved for rejection checks. Overlapping windows and the two directions are not independent.

| Group | A or B cases | Local IPI | Other recorder IPI | Original timing |
|---|---:|---:|---:|---:|
| 078 | 1 | 100% | 100% | 100% |
| 090 | 99 | 91.92% | 87.88% | 79.80% |
| 091 | 56 | 92.86% | 78.57% | 89.29% |
| 119 | 18 | 88.89% | 83.33% | 88.89% |
| Pooled | 174 | 91.95% | 84.48% | 83.91% |
| Equal groups (primary) | | 93.42% | 87.45% | 89.49% |
| Equal groups without 078 | | 91.22% | 83.26% | 85.99% |

**Failed with S19A’s published readings.** The preselected equal-group drop exceeded five percentage points and timing beat the alternate IPI. Pooled accuracy alone would hide the second failure. Of 160 original hits, 18 became misses; five errors were corrected, 142 stayed right and nine stayed wrong. No ties here. Alternate accuracy on A was 78.95%, on B 95.00%. Omitting 091 reverses the timing comparison but not the overall verdict. A stricter clock and gap screen alone gives 94.79% local versus 90.16% alternate and 88.01% timing. Removing nearby clicks in all four views gives 90.62%, 82.31% and 86.67%. These screens change the cohort. Five-click and greedy nonoverlap scores are also in `scores.txt`.

**An unseen option matters.** Accept the nearer slot only within .05 ms when the other is at least .10 ms away. On 960 local A/B cases: 481 right, 27 wrong, 452 declined. On 59 third-role queries, eight falsely accepted, above the 10% limit. Neither of two third-role paired queries was accepted, but that is far short of the required 20 on at least three groups. No open-set validation.

## After scoring: why an ordinary calibration cannot fix the swaps

In units of ms, with original recorder 090a and query measured on 090b, both of these cases originally matched role A correctly. Both pass the strict clock and four-view collision checks. Lines refer to S01 with the header as line one.

| A / B / X / alternate | A | B | Original X | Other X | What corrected X needs for A |
|---|---:|---:|---:|---:|---|
| 2212 / 2213 / 2214 / 2502 | 3.458333 | 3.241667 | 3.575 | 1.875 | greater than 3.350000 |
| 2074 / 2075 / 2076 / 2362 | 3.225 | 3.383333 | 3.150 | 3.350 | less than 3.3041665 |

The smaller input would need a strictly larger output. A shift, positive rescaling or any nondecreasing conversion for that direction cannot do both. For the second case, the substitute even passes the acceptance gate for **B**, the wrong slot.

More generally a desired strict choice imposes an upper or lower bound at the anchor midpoint. Two incompatible requests must lose at least one strict win. [Calibration output](calibration.txt) lists **15 disjoint conflict pairs** for reproducing the original choices; disjoint here means no reused *decision*, not independent recordings. `calibrate.py` constructs a nondecreasing staircase attaining the complementary number. [A second calculation](check.txt) maximizes agreement by dynamic programming over intervals between midpoints, not conflict matching.

| Target | Cases | Uncorrected strict hits | Best shift | Best nondecreasing |
|---|---:|---:|---:|---:|
| Restore original choices | 174 | 151 | 153 | 159 |
| Match annotation | 174 | 147 | 150 | 158 |
| Keep originally correct choices | 160 | 142 | 143 | 148 |
| Restore original, strict clock and clean | 132 | 118 | 119 | 121 |

Separate optima per direction and objective. Ties do not count as wins here. These are in-sample ceilings, not predicted accuracies. Correcting both templates, using waveform features, geometry, or a time-varying map is outside this argument.

**Where the flips concentrate.** We noticed short readings after seeing errors. At least one query median was below 2 ms on 19 decisions (10 distinct links). All changed sides. Among the other 155 only four changed (three of 83 links). This split was selected after inspection and the nearest-template rule itself is sensitive to extreme values. Across all linked codas with available medians and one reading below 2 ms, doubling the smaller value landed within .10 ms of the other only 3/15 times. A constant 3 ms did so 6/15 times. No simple half-period fix; there is no paired waveform check here that could identify a specific pulse or echo.

**Tempting rescue, not the primary rule.** Use timing except where the original pulse gate accepts. Equal-group agreement on the 174 alternate views rose to 95.19%. Seeking missing record names using unique tag/onset, count and all-gap agreement added 388 local triples without reusing any original scored row as an anchor. On the 310 additional A/B decisions the hybrid scored 83.23% pooled versus 79.03% timing and 73.39% pulse. Combined across 1,270 known local decisions, equal-group scores were 87.05%, 80.30%, 81.46%. Even requiring agreement between timing and an accepted pulse choice falsely assigned 23/137 third roles, including 18/78 added cases (all 78 on 061). This is not a way to rebuild unlabelled conversations.

## Replaying the review (23 December, post hoc)

[@DenisSergeevitch’s review](https://github.com/DenisSergeevitch/whales2human/pull/1825#pullrequestreview-6470982054) reports that removing ten links permits 155/155 strict restorations. This result and the 19/23 split were already known before this check. Reuse the same four groups, not a new test set. Change neither the [original plan](plan.md) nor the [full calibration](challenge.md).

- Start with the 174 paired A/B decisions. Group the two possible directions by the unordered pair of S01 X line numbers. Flag a link if **either X** has first-three median IPI strictly below 2 ms. Do not screen A or B. Count changes and distinct links separately. Remove both directions of every flagged query link, then recompute the strict maximum for **restoring the local choice**, per directed pair with A and B fixed. Check by both conflict matching and dynamic programming. Any remaining conflict would contradict full recovery on this subset.
- For each distinct X view use the exact S19A join and its `Focal` annotation (1 wearer, 0 other, otherwise unknown), never the role number across tags. Count sub-2 ms views by flag value against all query views of that class. For links straddling 2 ms, count the flags on the low and high sides separately. Report by date and pooled. Short readings on both wearer and other views at similar rates would weaken the measurement explanation from [the sw061b audio audit](../../theories/current/audio-ipi.md). Only paired audio with independent source assignments could adjudicate these particular readings.

**Leading alternative: the table can underestimate pulse spacing for other whales.** [@egbred’s audio audit (#748)](../../theories/current/audio-ipi.md) estimated errors in published S19A pulse intervals for 22.5% of non-wearer views versus 0% of wearer views on **sw061b**. Of 20 table errors in its large-disagreement census, 19 were too low. That tag is not one of our paired groups. The audit motivates a check here, not a transferable error rate.

The ten flagged links accounted for **19 of 23 changes**. Each had just one short view, always attributed to a whale other than that tag’s wearer. The higher reading was attributed to the wearer in eight links and to another whale in two. Among all 186 distinct X views, **10/118** marked other and **0/68** marked wearer were short; none had an unknown flag. Six of the ten links came from 091. These labels are not independent localization, and a low value alone does not establish an error.

| Group | Short / other views | Short / wearer views | Flagged links | Retained decisions | Raw changes retained |
|---|---:|---:|---:|---:|---:|
| 078 | 0/1 | 0/1 | 0 | 1 | 0 |
| 090 | 2/76 | 0/32 | 2 | 95 | 4 |
| 091 | 6/28 | 0/28 | 6 | 44 | 0 |
| 119 | 2/13 | 0/7 | 2 | 15 | 0 |

**Post hoc calibration.** On the 83 remaining links, 151/155 choices already agreed after the swap. Allowing a shift per direction raised that to 152; refitting a nondecreasing curve per direction with the answers known restored **155/155** strictly. Only **146/155** original choices matched the annotations. The full set’s 15 unavoidable losses therefore depend on including the flagged links, not necessarily on 15 incorrect readings. We selected the split after seeing errors and have no paired audio check of these calls. The planned rule still fails on S19A’s published readings.

[Recount](check.txt): `check.py` verifies the joins, compares the two optimizers on the retained decisions (`DP post-hoc-retained local`: cases, best shift, best nondecreasing) and prints `post hoc` counts by group and pooled (`None`). The two directions can share a link even when the X medians tie; we use row IDs, not pulse order, to count it once.

## Different year: what the recorder alone can tell us

On two 2018 dates we used annotated windows of mono audio, not S19A IPIs. The measurement and target both change. The binary label is Focal vs non-Focal, **not** two identified whales. This tests transfer of a rule, not the same-recorder substitution again. We fixed the raw lag extractor and comparison against nearest log peak level before this score. [Waveform plan](transfer.md) · [per-sheet results and misses](transfer.txt) · [file hashes](may.tsv).

| View | Trials | Timing | Raw delay | Raw override of timing | Level | One bit (post hoc) |
|---|---:|---:|---:|---:|---:|---:|
| May 20, 140b | 82 | 76.83% | 65.24% | 75.61% | 88.41% | 66.46% |
| May 23, 143a | 55 | 83.64% | 68.18% | 81.82% | 90.91% | 89.09% |
| May 20, 140a, alternative only | 37 | 83.78% | 90.54% | 78.38% | 86.49% | 87.84% |

**Failed transfer.** Equal primary dates: 78.71% hybrid, 80.23% timing, 89.66% level. Across 137 primary trials the raw override fixed five timing errors but introduced seven. Using the worksheet IPI instead changed eight choices, all for the worse. Greedy disjoint thinning left 62 trials: hybrid beat timing on both dates but lost to level on both. Removing triples with any peak reaching .999 full scale left 33 and **one**; a reliable two-date unsaturated comparison is unavailable. Scores give half credit to ties. Do not add both May 20 views.

**Post-score [shortcut check](shortcut.md) ([results](shortcut.txt)).** With only one bit per series (any of three peaks near full scale), 143a gave 46 correct, three wrong and six tied. On 140b it gave 34 correct, seven wrong and 41 tied. A near-limit peak does not prove clipping. We also replaced the query level by that of every eligible query in other sheets of the same tag, averaging by donor class within trial. Same-Focal-class donors scored 82.16% and 85.11%; opposite-class donors 14.94% and 11.57%. Giving the classes equal weight yielded 48.55% and 48.34%. The same-class scores **missed** the planned within-five-point diagnostic on both dates. The donor test uses the answer for grouping; it is not a predictor. Much of the accuracy is compatible with a broad class difference, but we cannot attribute the entire result to that shortcut. Neither distance nor direction was experimentally controlled.

**Next discriminating observation:** synchronized, non-saturating recordings at several receivers with independently localized callers. Keep a third plausible caller, compare different animals at matched received levels and the same animal across angles, and withhold entire encounters and individuals. Only then try a forward listener forecast with earlier movement and shared context. No playback, translation, cause or receiver claim.

## Reproduce

Run in `experiments/voice-id`. Python 3.12.16, NumPy 2.5.5, xlrd 2.0.2, soundfile 0.14.0 and libsndfile 1.2.2. Use a new external directory. Review the URLs and terms before downloading. The CSV analyses need only Python's standard library. The full replay reads two CSVs and checks 27 worksheet/audio pairs; 17 sheets enter the waveform comparisons including the alternative. Hashes are checked before parsing. Do not use `-O`.

```bash
set -eo pipefail
D=$(mktemp -d)
mkdir -p "$D/may"
python3.12 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
for file in inputs.tsv may.tsv; do
  while IFS="$(printf '\t')" read -r sha name url; do
    curl --proto '=https' --retry 2 --max-time 120 -fsSL "$url" -o "$D/$name"
  done < "$file"
done
"$P" -I -m unittest discover -s .
"$P" -I voice.py "$D" | diff -u scores.txt -
"$P" -I calibrate.py "$D" | diff -u calibration.txt -
"$P" -I may.py "$D" | diff -u transfer.txt -
"$P" -I shortcut.py "$D" | diff -u shortcut.txt -
"$P" -I check.py "$D" | diff -u check.txt -
```

`check.py` re-reads both catalogues, reconstructs keys, full and thinned opportunities, collision screens and clock links, checks individual predictions and both calibration objectives, and recomputes May delays by direct dot products and checks donor comparisons. An alternative calculation is not another encounter.

## Credit and reuse

- S01: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm Whale Project (DSWP), 2024. Dialogue starts, gaps, counts and local roles [1][3]. S19A: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, DSWP, 2026. Retagged starts, gaps, counts and IPIs [2][3]. Overlapping 2014–2016 material, not independent recordings; 133 and 134 are grouped [4].
- S04: Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, 2025. Mevorach/CETI annotations, DSWP field work and Gubnitsky processing. First-sheet times, binary roles, reported IPIs [16] and FLAC samples [18]. Dates and exclusions follow the May inventory by @ilyavyukhin [17].
- Article terms are not assumed to cover external data. Separate dataset rights are unclear [3]. No source audio or original tables included. The project license applies to original project work only.

## Sources

[1] https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv

[2] https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv

[3] https://github.com/DenisSergeevitch/whales2human/blob/ef49090507958d655e957c5d23101dbd4205506e/SOURCES.md

[4] https://github.com/DenisSergeevitch/whales2human/blob/ef49090507958d655e957c5d23101dbd4205506e/experiments/galapagos-ocean/extensions/dominica/deployments.csv

[5] https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/07/bottcher_etal_2018.pdf

[6] https://github.com/DenisSergeevitch/whales2human/pull/71

[7] https://github.com/DenisSergeevitch/whales2human/pull/166

[8] https://github.com/DenisSergeevitch/whales2human/pull/297

[9] https://github.com/DenisSergeevitch/whales2human/pull/497

[10] https://github.com/DenisSergeevitch/whales2human/pull/747

[11] https://github.com/DenisSergeevitch/whales2human/pull/1424

[12] https://github.com/DenisSergeevitch/whales2human/pull/1734

[13] https://github.com/DenisSergeevitch/whales2human/pull/1766

[14] https://github.com/DenisSergeevitch/whales2human/pull/748

[15] https://github.com/DenisSergeevitch/whales2human/pull/1587

[16] https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K

[17] https://github.com/DenisSergeevitch/whales2human/blob/ef49090507958d655e957c5d23101dbd4205506e/experiments/next-role-transfer-plan.md

[18] https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE
