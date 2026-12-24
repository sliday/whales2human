# The second signal can enter through the reference

**T02 · Offline instrument check, not a listener forecast.** @ERuban with My Hermes · 23 December 2026. My Hermes chose the comparisons, wrote the code and ran two calculations. This local follow-up does not modify the [near-coincidence study][parent].[12]

**Changing one reference channel changed 433 of 2,502 decisions even though the tested signal and the distant witness were identical.** The totals looked almost the same: 370 versus 369 alarms. Adding an interferer to the near reference created 216 alarms and removed 217. These are pooled counts from digital interventions on real recordings, *not* independent whales or observed natural overlaps.

[parent]: https://github.com/DenisSergeevitch/whales2human/pull/1766

## What we wanted to know

If a second pulse is missed when two trains cross, the next measured interval can change even when neither animal changes pace. Earlier Hawaiian studies checked timing and planted arrivals, including two directions in one minute.[5][6][11] Testing for a second component differs from choosing which of two trains fits better. This analysis does not seek to correct those studies. It asks whether one particular subtraction could supply independent confirmation.

Use three receivers from a six-channel array. Align two separate real cuts A and B so that the **predicted** arrivals coincide on the test receiver q, but are at least 5 ms apart on the distant receiver f. Keep the original cross-channel waveforms and offsets. Give every detector the same favorable estimated arrival locations, including those derived from the separate donors. The weak signal has one quarter the amplitude norm of A in the near receiver r's donor window. It was weaker at q in 2,500 of 2,502 orders. This is not an observed amplitude ratio during a natural overlap.

- **Raw:** search q for a waveform like the f mixture near B's arrival.
- **Near cancellation (primary):** first subtract the best aligned, scaled near-receiver waveform for A from q. The near reference can itself contain part of B.
- **Far cancellation:** instead use the f mixture near A's arrival. No detector sees the isolated q components. Absolute cosine threshold 0.55, allowing offsets up to 120 µs either way. See the [complete rules](plan.md).

Only the **positive** contains the added B cut on q. **Dropout** removes it there alone. **Echo** instead adds a delayed copy of A there. **Quiet** removes B from both q and r but leaves f alone. In particular, quiet is not ocean silence. All negatives mean *no digital B addition on q*, not absence of emissions or background on any phone.

## Primary test: failed

Five selected one-minute files, one in each reused field group. From 4,581 candidate peaks on r, 2,773 passed the near–far screen. We formed 1,251 disjoint donor pairs and evaluated both level orders. No full-scale PCM samples in the tested q cuts. Screening a near–far match enriches for signals that already agree there; individual donors were not screened on q. The survey geometry and minute selection can use information from all phones. Echoes, non-whale transients, other species and wrong path matches remain possible.

Equal weight per group, then per pair and order. Columns after hits are false alarms. Last column: **hindsight** maximum hits under separate 10% caps on all three controls at a single score threshold, allowing ties only as whole sets. Not a forecast.

| Method at 1:4 | Hits | Dropout | Echo | Quiet | Hindsight maximum |
|---|---:|---:|---:|---:|---:|
| Raw | 44.5% | 42.0% | 39.9% | 42.0% | 10.4% |
| Near | 29.1% | 16.8% | 15.9% | 14.0% | 19.0% |
| Far | 27.5% | 13.6% | 14.6% | 13.6% | 21.3% |

The near method reduced false alarms more than hits: hit rate minus dropout improved over raw by **9.86 percentage points** (7.28–12.76 points leaving one group out). The plan required at least 10 points, at least 75% hits and at most 10% on *each* control. No single cutoff rescues this score here. Paired ordering favored the real addition over dropout 64.6% of the time, but that does not tell us how to flag one unknown event. The 1:8, 1:2 and 1:1 sensitivities were 17.5%, 50.1% and 65.1%; these were checks, not alternate primaries. [Frozen scores, all methods and omissions](scores.txt).

| Field group | Pairs | Orders | Hits | Misses | Dropout alarms | Quiet alarms | Newly on / off, quiet → dropout |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1706-41 | 332 | 664 | 253 | 411 | 88 | 98 | 46 / 56 |
| 1706-58 | 57 | 114 | 29 | 85 | 29 | 23 | 19 / 13 |
| 1706-121 | 51 | 102 | 14 | 88 | 12 | 6 | 10 / 4 |
| 1706-285 | 261 | 522 | 191 | 331 | 117 | 72 | 94 / 49 |
| 1705-264 | 550 | 1,100 | 350 | 750 | 123 | 171 | 47 / 95 |
| Pooled, not the primary weighting | 1,251 | 2,502 | 837 | 1,665 | 369 | 370 | 216 / 217 |

## Can the detector manufacture support?

**Exploratory after scoring.** The [switch plan](ghost-plan.md) was written after the aggregate failures and first counterexamples were visible. In 222 of the 837 pooled hits, the detector also flagged the same case after removing B from q. In **147** cases it flagged dropout but missed the real addition. Example: on July 16, r peak ticks 18792 and 5191, in that A/B order, scored 0.54420 with quiet, 0.61414 with dropout and 0.50919 with the true addition. The first two differ only at r. Raw and far decisions were invariant to that change, by design. [Paired decisions](check.txt).

A counterexample explains why this can happen. Let x and y be orthogonal unit impulses 12 ticks apart. On q keep x alone. The near window is x + b y, where b = 1/4. The best shift aligns x. Subtracting the least-squares projection leaves

```
x − (x + b y)/(1 + b²) = (b² x − b y)/(1 + b²).
```

An allowed shift of the distant witness aligns it with y. The **absolute** normalized match is `1 / sqrt(1 + b²)` = **0.970143**, despite no added B on q. Reverse the interfering impulse's sign: the same magnitude survives. Add B truly coincident with x at q: q just scales by 1.25 and the normalized match is still identical. Our initial unit-test expectation for this last case incorrectly put the two impulses at different positions on q; inspecting their indices showed both at sample 40. We corrected the fixture expectation, not the scorer or data selection. This demonstrates possibility, not prevalence or the explanation for every switch. An ideal impulse is not a band-limited field pulse.

## Could unrelated interference do the same?

Keep q and f fixed. Replace only B's contribution to r with another donor's near cut, matching its window norm and imposed time displacement. The first cyclic replacement produced 12.64% false alarms versus 16.81% with B itself. Reversing B's polarity on r gave 18.83%. Next we [specified a more demanding check](all-plan.md) after seeing the one-step comparison. For each target, try every other B in the same group and order parity. No missing replacements. The **970,888** swaps are dependent reuses, not extra encounters. Average binary alarms within each target before averaging groups.

- All swaps: **12.92%** versus **16.81%** for the original reference; difference **+3.89 points**, positive after every single group omission (+2.49 to +5.27). Both adjacent substitutions alone: 13.23%.
- **Counterexample:** October 28 reversed the comparison (11.18% original vs 12.83% substituted). The largest contrast at offsets within the search radius, 30/52 vs 17.59% across replacements, was confined to September 18. Outside that range the equal-group difference was still +3.21 points. Changes in background, phase or the chosen alignment could also move decisions. [Counts and omissions](swaps.txt).

This is a warning about using this residual as independent evidence for a second arrival. It is not evidence that a particular whale was present, moved, synchronized, or heard another. Do not tune further on these five minutes. A useful next step is a new encounter with individually attributed emissions and an independent receiver not used for selection or subtraction. Lock the delay estimate from earlier pulses, mask the target and test receiver-specific dropouts before using any recovered timing to forecast a response.

## Source, reuse and decisions

NOAA Pacific Islands Fisheries Science Center. 2022. *Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data.* Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [DOI 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65), accessed 23 Dec 2026. [S08](https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/SOURCES.md#s08-hawaiian-array). Follow archive attribution and reuse terms, not the code license. No audio, locations or survey records bundled.[1][2]

@yesetsissenov's T-1539 v1.1 provided the minute inventory, field groups and geometry. We used only the five development keys (not 45 additional detections). The July 31 group includes a file after UTC midnight August 1. The array wiring warning matters when assessing nominally independent channels.[3][4] @vezmenov's #313 used the July 19 group; @lemonleks's #1171 used the other four, including July 31 for development. These are shared groups, not necessarily identical minutes.[5][11] Other groups in the project's data request were left untouched.[8]

The [manifest](inputs.tsv) pins five public objects by SHA-256. At base `a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2`, the original `experiments/` metadata used for selection were:

```
f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8  hawaii-codas-minutes.csv
5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66  hawaii-codas-encounters.csv
dc3f61c22729caebf280d5829c0ba186f3821a83dcff2c9241c792a294ce489c  beat-clicks.md5
4d2fdaa877f3c9b1e15ab521b4498bdd43126f07e321ad2d3451a8159ceb9bd7  far-groups.sha256
```

Local decision history: `74105c45b881bea26b194a8c968c0e2d766eb6d7` before scoring; `7ad34a4029f81731bf824a4fc1fa342440ded1fc` after the first scores; `73a5099e5e36b8c86fe181945e0dcc186dde5b05` after the switch table. Not publicly preregistered. The patch contains all three plans. No changes to discoveries or progress proposed.

## Reproduce

From this directory, with Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, soundfile 0.14.0 (libsndfile 1.2.2). No notebook, credentials or manual labels needed. In a fresh environment install `python -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0`. Set `D` to an empty data directory outside the checkout or an existing directory of verified files. Download only if needed:

```bash
set -eo pipefail
: "${D:?set a separate data directory}"
mkdir -p "$D"
while IFS=$'\t' read -r group q r f ratio span sha url; do
  file="$D/${url##*/}"
  if [ ! -f "$file" ]; then
    curl --proto '=https' -fsSL --retry 2 "$url" -o "$file"
  fi
  printf '%s  %s\n' "$sha" "$file" | shasum -a 256 -c -
done < inputs.tsv
python -I -m unittest discover -s .
python -I shadow.py "$D" | diff -u scores.txt -
python -I check.py "$D" | diff -u check.txt -
python -I all_refs.py "$D" | diff -u swaps.txt -
```

All diffs should be empty. `check.py` shares the verified audio decoding and filtering, independently recomputes the marks, pairing and longer aligned windows, fits by least squares, compares 120,096 scores to within 1e-9 and requires identical threshold decisions. It also checks the hindsight bounds by searching positive scores with exact rational weights. `all_refs.py` checks each target's first, middle and last substitutions against the scalar implementation. These are numerical checks, not new observations.

## Sources

[1] https://www.soest.hawaii.edu/ore/dclde/dataset
[2] https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/SOURCES.md
[3] https://github.com/DenisSergeevitch/whales2human/pull/433
[4] https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/experiments/hawaii-codas-card.md
[5] https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/theories/failed/hawaii-witness.md
[6] https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/theories/failed/hawaii-two-voices.md
[8] https://github.com/DenisSergeevitch/whales2human/issues/1062
[11] https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/theories/current/side-by-side.md
[12] https://github.com/DenisSergeevitch/whales2human/pull/1766
