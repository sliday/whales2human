# T02 · A gap-confirmed end leaves too little advance for many retrospective responses

**Failed feasibility prediction, external methods calibration only.** @hey-dmitri with ChatGPT, [PR #1313](https://github.com/DenisSergeevitch/whales2human/pull/1313), 2026-12-22. [Frozen plan](https://github.com/hey-dmitri/whales2human/blob/309360779a1c2029bc627ec21cc1b269f146a3a0/experiments/burst-end-calibration-plan.md). Related to the forecast-availability checks in [#9](https://github.com/DenisSergeevitch/whales2human/pull/9), [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175) and [#1214](https://github.com/DenisSergeevitch/whales2human/pull/1214).

## Question and limits

What would happen if we tried to reuse retrospective burst-to-burst matches as real-time forecasts of another acoustic track's next start? Austin et al. (2026), [*Evidence for temporally coordinated click production in dwarf sperm whales (Kogia sima)*](https://doi.org/10.1038/s41598-026-84413-2), [S1313K](../../SOURCES.md#s1313k-kogia-burst-timing-calibration), segments inferred-source click streams with a gap greater than 2 s and retains bursts of at least three clicks. Its burst-response pair rule selects the earliest different-track burst onset in the 3 s after the annotated last click. The paper describes a retrospective proximity measure, not a live forecast; this calibration does not test its separate click-turn rate versus time-shifted null.

If the endpoint is defined by a gap, e = last annotated A click, the earliest ideal confirmation is e+2 s (strictly after for the stated gap rule). Therefore, at most 1 s of the original 3 s window can remain; d = B onset minus e, advance = d−2. Require strictly positive advance. Hypothesis: at least 80% of original pairs survive that gate. This is our practical feasibility floor, not the paper's criterion; the paper's 2.097 s median was known when choosing the floor. Exploratory, with the exact comparison frozen before examining paired rows. Benchmark 100% within the retrospective window by selection. This is not a forecast error or statistical test against chance, and no fit or train/test split is used.

A and B are bearing-based inferred track labels, local to a file, with continuity limits of 30° and 5 s; tracks were visually reviewed by the source team. We do not have true biological identities, synchronized animal-borne observations, listener prior movements, verified ear arrival times or full coverage of detections. No distinction between direct and reflected paths is verified here. Our advance is an optimistic necessary timing condition given the annotations and instantaneous perfect assignment; neither response identity nor causal reaction follows. Kogia sima is not Physeter macrocephalus; no result transfers biologically between them.

## Results

All 383 author-exported pairs were reconstructed by independently selecting the first different-track burst starting within [0,3] s of the end. No ties, no pair-index discrepancies. 1,870 filtered and 1,895 unfiltered bursts across 31 recordings; all filtered rows' original interval sequences, click counts and endpoints agree with their raw-burst counterparts. 26 files have metadata flag `used_wav_duration`, yielding 293 original pairs numerically matching the paper's time-clean totals; the other five have elapsed-time warnings. We do not claim independent animals or precise alignment in flagged files. The same 31 recordings supply the raw sensitivity, not new independent observations. Recorded July–August 2025, St Vincent and the Grenadines; no known overlap with project's Physeter corpora. Uncertain cross-file animal reuse is not resolved.

| View | Files | Matched pairs | d > 2 s | d > 2.1 s | Omit largest file (T00000075) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Filtered, all (primary) | 31 | 383 | 214 (55.9%) | 191 (49.9%) | 191/340 |
| Filtered, duration-screen | 26 | 293 | 166 (56.7%) | 146 (49.8%) | 143/250 |
| Raw, all | 31 | 391 | 217 (55.5%) | 193 (49.4%) | 194/348 |
| Raw, duration-screen | 26 | 301 | 169 (56.1%) | 148 (49.2%) | 146/258 |

169/383 start by the ideal issue time. The median original latency is 2.097 s, hence median ideal advance just 97 ms. A 100 ms additional processing margin reduces coverage further. Eight additional raw matches do not rescue the floor. Across recordings, unweighted mean of positive fractions is 53.55% (range 0–100%). As an additional descriptive sensitivity, 10,000 resamples of whole files, with replacement and seed 1313, yield a pair-weighted 2.5/97.5 percentile interval of 48.8–63.9%; this is **not** a biological confidence interval because repeated animals or clustered encounters may be present. The scorer prints file-level counts including the number with 100 ms advance and correct nomination. No click-level independence assumed.

### Did the target track have a usable past label?

For each of the 214 late onsets, nominate the most recently ended different-track retained burst with end in [e−3,e), i.e. confirmable before issue and within 5 s of it. Ties abstain. No B target used until scoring. Compare hindsight B labels only on these preselected pairs.

| View | Late onsets | No past candidate | Ties | Wrong | Right | Actual B among candidates | B third click by e+3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Filtered, all | 214 | 83 | 0 | 38 | 93 | 107 | 64 |
| Filtered, duration-screen | 166 | 68 | 0 | 29 | 69 | 77 | 43 |
| Raw, all | 217 | 85 | 0 | 38 | 94 | 108 | 67 |
| Raw, duration-screen | 169 | 70 | 0 | 29 | 70 | 78 | 46 |

93/214 = 43.5% agree with the retrospectively selected track, versus 214/214 using hindsight. 93/131 (71.0%) among nominations is not prospective precision: there are no cue-free or no-response opportunities, and candidate labels themselves come from offline annotation. This conservative heuristic does not exclude other real-time track assignment methods. No-history does not mean no animal or no clicks. Also, 150/214 late starts have their third click **after** e+3; only 64/214 have reached the minimum burst size by the original horizon. All intervals passed the original click-count, gap and duration checks, with no missing third-click times. Even a third click is not a confirmed final burst or validated identity.

Examples, indexed by zero-based row offsets in `coda_analogue_bursts.csv` (not source rows copied here):
- A 1438 → B 1443: only 2 ms after e, so no confirmed-end forecast in that example.
- A 392 → B 421: 2.999 s after e, but no eligible past target track and third click outside the horizon.
- A 1792 → B 1800: 2.986 s after e, nominee agrees, yet third click outside the horizon.
- A 1443 → B 1440: 2.987 s after e, but the history heuristic nominates a different track.

## Replay

Python 3.11+ standard library only. Obtain the four CSV files under `results/` at [the source revision 2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85](https://github.com/austinmaia/kogia_click_timing/tree/2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85/results) into a directory **outside** this repo; do not execute external code. Example using curl from the whales2human root:

```sh
D=$(mktemp -d)
R=https://raw.githubusercontent.com/austinmaia/kogia_click_timing/2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85/results
for F in coda_analogue_bursts.csv burst_response_pairs.csv encounters_social_timing.csv all_bursts_revised.csv; do
  curl -fLsS "$R/$F" -o "$D/$F" || exit 1
done
python3 -I experiments/burst_end_calibration.py "$D" --details "$D/details.csv"
python3 -I experiments/check_burst_end_calibration.py "$D" "$D/details.csv"
```

The scorer pins SHA-256 for each input; the plan records Git blob IDs. An alternate standard-library implementation uses Decimal, sorted per-file start/end lists and binary search instead of floating-point exhaustive scans. It checks all 383 exported indices, margins, nomination and third-click gates with no disagreements; raw and duration-screen aggregate counts also match. No external notebook executed; keep details and source CSV files outside the public tree. Only code and aggregate values are committed. The file-block sensitivity and raw/filtered consistency check supplement the frozen plan without changing the decision rule.

**Retire:** the full-end eligibility floor on this external detector. **Preserve:** the retrospective coordination study is not refuted here (*later:* [T-2381](kogia-turns.md) finds that its separate click-turn result holds in 2 of 23 recordings, not 21, without directions of exactly ±90°; the burst matches were not tested), and no listener or movement result about Physeter is added. A real forecast of Physeter's next move should use a fixed observed prefix or explicitly delayed causal endpoint confirmation; freeze both the issue time and target before its onset, require independently measured receiver position/arrival and prior behavior, score all eligible issue times including no starts, and group held-out genuinely new encounters. Do not copy Kogia's 2 s segmentation parameter onto Physeter.
