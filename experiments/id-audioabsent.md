# A fixed reference pair admits outsiders, but the ranking advantage fails

The [planned](id-audioabsent-plan.md) test asks which of two later queries scores higher against the **same two earlier clips**. Exactly one query carries a represented catalogue label. At most 13 comparisons can avoid reusing every PCM component across the archive-screened panel. Removing mixed components and cross-label window intersections leaves at most **two**. The stricter panel just reaches the two-day scoring floor and loses the advantage over the cosine gap.

| Query dates in 2005 | Comparisons | Maximum profile | Closest level | Cosine gap |
|---|---:|---:|---:|---:|
| Feb 1 |1789|99.68%|64.37%|60.60%|
| Feb 2 |1516|54.13%|57.35%|60.82%|
| Feb 3 |4000|71.88%|44.62%|54.59%|
| Feb 7 |35|82.86%|34.29%|51.43%|
| Equal dates |7340|77.13%|50.16%|56.86%|
| Unmixed, Feb 1–3 |48|62.89%|46.67%|66.67%|

Each entry measures how often the represented query outranks the outsider. It does not require the winning clip to have the right label. Average comparisons within each exact reference pair and query date, then reference pairs equally per date, then dates equally. There is no acceptance threshold.

## Limits of support

The 2,656 archive-screened triples admit 36,240 same-day third-label combinations. Applying the outsider screen and detection spacing leaves 35,767. Matching rhythm leaves 22,613 with no further count loss, excluding shared components leaves 21,331 and matching the joint duration ratio leaves 7,340. These involve 212 reference pairs, 39 represented and 40 outsider clips, 76 distinct clips from 59 components. February 18 loses all alternatives at rhythm matching. February 7 has only two represented and two outsider clips.

On the broader panel, the maximum profile wins 88.32% when both queries select the same reference. It wins 81.50% on the subset where both comparison rules fail. These conditional results reuse the same queries. Removing January 23 from every role puts the profile below the gap (74.13% versus 76.44%). Across single-label omissions the profile ranges from 69.26% to 99.95%.

The unmixed panel covers 15 reference pairs, nine represented and ten outsider clips. Without January 23, or without 5727, it scores 32.08% versus 87.50% for level and 64.58% for the gap. Removing 5560 empties it. The two disjoint comparisons can span two query dates, with no assurance of independent recording conditions. More reference dates and different label combinations are needed to distinguish label-specific signal from the day and recording setup. No source attribution or operational rejection rule follows.

## Calibration and reference selection

[Calibration on two intervening dates](id-audiocalibrate.md) covers 12 query clips. One clip accounts for all 12 false outsider accepts under the maximum rule.

[Same winning candidate](id-audiofalsewinner.md) does not guarantee identification. Even when both proposed labels are wrong the member ranks higher in 80.61% of comparisons. Omitting January 23 reduces it to 36.68%.

[Thresholds from different earlier pairs](id-audioglobalcut.md) cover 1,753 slots, but only 21 query clips. In the unmixed panel, 19 of 21 outsider slots pass the maximum rule on one date.

[Reversing membership](id-audiolabelbias.md) while holding both queries and a distractor fixed changes the preferred query correctly both ways in 35.06% of weighted comparisons. One query stays ahead in 62.94%. Every reference is from January 23.

[Matched quotas](id-audioglobalrisk.md) expose the source of the 19 errors. All 34 unmixed decisions agree with the broader calibration. Accepting either all or none per pair leaves no advantage over random selection at that volume.

[Removing the shared distractor](id-audiofavored.md) reduces persistent query preference from 62.94% to 18.00%. February 7 supplies only one query pair and there are at most four disjoint trials.

[Subtracting background similarity](id-audiohub.md) lowers the overall member ranking from 77.13% to 73.50%. The reciprocal comparison improves only because of one query pair on February 7.

## Peak matching with marked clicks

[Distance to the nearest peak](id-audiopeakreject.md) ranks members above outsiders in 84.54% of weighted comparisons versus 77.13% for the profile. The lead over both alternative scores does not survive the unmixed exclusions.

[Historical peak thresholds](id-audiopeakcut.md) produce 595 correct issues and no errors on the broad panel, giving up 199 hits versus maximum cosine. Every issue has an exact integer lag match. The unmixed rule accepts six of 21 outsider slots.

[Close reference peaks](id-audiopeaktrade.md) give 99.98% weighted membership ranking but only 64.48% for choosing the correct name. The 595 accepted historical slots above reuse just 14 clips, with 554 slots attributed to catalogue label 5560.

[Pulse deletion](id-audiopeakfragile.md) preserves 443 of 595 historical hits across all 125 combinations. The other 152 sometimes abstain. Three previously withheld slots can receive incorrect names.

[Aligning marked centers to nearby peaks](id-audioguardalign.md) retains five exact and two partial intersections. Across six queries and 20 references, all 348 marked decisions stay unchanged at both alignment widths.

[Equally optimal anchor choices](id-audioguardties.md) allow 372–598 correct broad offers and zero errors under frozen thresholds. On unmixed audio, 11 hits persist alongside four to seven outsider errors.

[Recomputing calibration](id-audioguardrecal.md) breaks the zero-error result. One equally scoring alignment of historical clip 170 changes its lag by one sample. Broad hits rise from 595 to 627 and ten false offers appear on two clips. The 512 joint choices allow up to 31 errors.

[Unanimity across anchor choices](id-audioguardunanimous.md) retains 368 broad hits across eight clips, with at most one issue when no PCM component may be reused across evaluation or calibration. Four unmixed errors survive.

[Parabolic interpolation](id-audioguardfine.md) adds 20 broad hits under recalibration. Twelve come from clip 283. Holding issue counts fixed leaves the original 595 decisions unchanged in the broad panel and replaces one unmixed error with a hit.

[Single alignment substitutions](id-audioguardfineties.md) retain at least 16 of 20 extra broad hits with fractional lags. None of the 35 relevant substitutions creates a broad error. Unmixed errors range from three to six. Clip 283 has only one alignment.

[Two simultaneous alignment changes](id-audioguardfinebound.md) give no broad errors in 3,223 scenarios. Outer bounds alone leave 17 unresolved slots under more changes.

[A consistent joint change](id-audioguardwitness.md) makes reference 172 win as 5560 for outsider query 216, labelled 5561. All 15 candidate errors on 283 are excluded. The search stopped at the first counterexample, leaving one other slot unresolved.

## Finding clicks without marks

[Whole-clip peak search](id-audioblindcut.md) removes the error-free result. Searching the query alone leaves 328 hits and admits outsiders in 77 slots from three clips. Searching both sides leaves 124 hits, 37 wrong member names and 78 outsider accepts.

[Interval constraints](id-audioguardreject.md) reduce false outsider offers from 78 to 44 overall when searching both sides, but increase them from 36 to 44 on comparable slots. All 1,021 comparable slots come from one day.

[Requiring the same name from both searches](id-audioguardconsensus.md) leaves 67 hits and 18 false outsider offers on just two clips. Random thinning of the interval rule to 85 offers gives 17.56 expected outsider errors.

[Collapsing repeated votes](id-audioguardvotes.md) leaves four hits and two outsider errors in the broad agreement panel. All six decisions depend on the same five winning reference components. Pair eligibility uses catalogue labels.

[Removing the companion requirement](id-audioguardroster.md) adds 1,502 broad slots, but only 13 have a calibrated day and reference pair. Both searches work on just one added query, which both refuse.

[Applying fractional thresholds to automatically selected peaks](id-audioguardfineblind.md) doubles total errors from 52 to 104 across 1,021 comparable slots under interval constraints. Both lag methods select the same slots at equal volume.

## When different labels share identical audio

[Waveform comparison](id-audioguardoverlap.md) pairs every one of the 18 false agreements with a hit on identical references and five byte-identical query windows per method. Removing shared windows costs 34 hits and leaves no input on the four affected clips.

[Rejecting exact five-window duplicates](id-audioguardduplicate.md) retains 33 correct agreement issues and no errors in the 49-query batch. Expanding the scan to 66 same-rhythm clips reveals duplicates for both surviving queries too. No agreement issues remain.

[Across all screened dates](id-audioguardceiling.md), 13 identical waveform pairs carry conflicting labels among 80 clips with both searches available. Any deterministic classifier using only these two sets of cuts can match at most 67 labels. Zero errors require at least 26 abstentions.

[Removing shared audio before search](id-audioguardseparate.md) leaves none of the 40 marked clicks accessible on the eight focal clips. Across 38 clips, both removal and the reflected control leave 21 of 190 marks and zero complete series.

[Expanding the acoustic context](id-audioguardcontext.md) leaves all 13 conflicting pairs identical throughout the shared recording, including the timing between peaks. The first difference is a file boundary.

## Separating overlapping series

[Two disjoint series](id-audioguarddual.md) are geometrically possible for eight of the 13 conflicting pairs. Only three pairs retain all ten target peaks in the candidate pools, none on February 3.

[Joint ranking of two series](id-audioguardassign.md) raises matched marks from 36 to 48 of 130 under historical limits. With the assignments fixed, none of the 13 pairs has both series fully recovered. Allowing the two series to swap gives one complete pair out of 13.

[Grouping by single-pulse lag](id-audioguardpartition.md) matches 72 of 130 marks versus 68 chronologically when swaps are allowed. The gain comes from two pairs and survives every date omission. With assignments fixed, both rules match 48 marks.

[Five earlier pairs without timing limits](id-audioguardearly.md) give 12 of 50 matches after swaps, versus ten chronologically. Other equally optimal partitions allow ten to 13. The gain fails the tie sensitivity check.

[Permuting pulse lags](id-audioguardnull.md) yields 66.16 expected matches versus 72 after swapping series, with only six informative pairs. With assignments fixed, 48 matches fall below the 48.96 expectation. Omitting February 1 raises the swap tail to 0.122.

[Preserving the cyclic order of pulse lags](id-audioguardcycle.md) makes 72 matches common. Exactly 4,800 of 10,000 shared-date shifts reach that score. The apparent separation gain depends on the control.

## Assigning names to separated series

[Assigning series with both names supplied](id-audioguardorient.md) matches 47 marks against 23 by chronological order on ten supported pairs. Including three refusals, the comparison becomes 47 versus 48 across all 13 pairs.

[Removing the supplied names](id-audioguardopen.md) gives eight correct name pairs, three substitutions and two refusals. Seven correct pairs come from February 3. All three missing-name cases substitute 5561 for 5130. No pair has both series recovered in full.

[Rejecting pairs outside historical lag ranges](id-audioguardrejectpair.md) gives six correct rosters and seven refusals, with no fully recovered pair. Five correct rosters are on February 3. Hiding one enrolled name still triggers three false rosters in 20 tests.

[Varying historical marks](id-audioguardpairties.md) leaves six accepted rosters and seven refusals under all 2,048 joint lag choices with full history. Only 23 of 60 marks match their assigned name. Three false offers in the 20 hidden-name tests persist.

## What would test identification on a new recording?

The six accepted pairs above come from two dates. Four share the same two estimated lags, 148 and 150 samples, up to order. The [pair decisions](id-audioguardrejectpair-pairs.csv) count repeated comparisons on selected overlapping clips. They cannot establish how often an unfamiliar animal would be named incorrectly.

A prospective test needs later encounters with independently verified emitters, including absent names and different speaker combinations on the same day. Freeze the gallery, extraction rule and rejection limits before scoring. Hold out entire encounters, keep all copies of the same sound together, and count correct assignments, wrong assignments and refusals per encounter. Score recovery of both series separately from choosing the two names.

## Local verification

[Code](id_audioabsent.py) · [Filtering](id-audioabsent-support.csv) · [Maximum disjoint counts](id-audioabsent-capacity.csv) · [Comparisons](id-audioabsent-comparisons.csv) · [Rates and omissions](id-audioabsent-summary.csv). The duration panel includes mixed components. Unmixed additionally excludes any mixed component and #2144 cross-label window endpoint. Use Python 3.11, NumPy 2.4.6 and SciPy 1.17.1. Supply `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project ([S01](../SOURCES.md#s01-dominica-dialogues)) and [S07](../SOURCES.md#s07-wham-clips) WAV files 1–362 from Paradise et al. and DSWP under `../inputs/S07/`. Save [triples](https://github.com/alitsvin/whales2human/blob/30d757392f5c7cfdbdda9a11001efc344d3a5448/experiments/id-audiolink-triples.csv), [archive screen](https://github.com/alitsvin/whales2human/blob/30d757392f5c7cfdbdda9a11001efc344d3a5448/experiments/id-audioscreen-clips.csv) and [components](https://github.com/alitsvin/whales2human/blob/9b268fb332c15303455960873776184ffd7c496f/experiments/id-audioindependence-components.csv) under `../inputs/` with their original filenames. The packing solver uses a zero relative gap target with numerical residual below 1e−10.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioabsent.py ../inputs ../inputs/id-audiolink-triples.csv ../inputs/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
