# Cross-day profile matching depends on which 19 disjoint triples are used

**Screened estimate.** On 2,656 comparisons involving 43 later queries, four catalogue labels and five dates, the profile matches the catalogue label in 90.67% of weighted comparisons versus 63.80% for level, 53.27% for gap shape and 50.43% for duration. These are two-choice comparisons at one rhythm. The [post-score recalculation](id-audiolink-rescore-plan.md) uses the committed eligibility mask in all three roles. See the [screen rows](id-audiolink-summary.csv) for omissions.

[Maximum disjoint sets](id-audiobalance.md) contain 19 triples. After the 2 ms screen all 64 outcome-blind selections favor profile over level by date and name. These selections overlap. Exact bounds on the raw advantage range from −3 to +17 correct decisions, so the direction can reverse.

[Archive-wide duplicate screening](id-audioscreen.md) confirms the two exclusions below the 2 ms limit. The unfiltered counts below are retained for audit.

## Original unscreened comparison

The [planned](id-audiolink-plan.md) primary advantage survives
each date and name omission. It weakens when no audio component
can recur across trials. **Every qualifying call has type 1+1+3.**
Only 44 later queries from four labels enter, including just one
on February 18. The 2,955 combinations reuse 83 clips from 63
PCM components.

| Panel | Triples | Queries | Profile | Level | Gap shape | Duration |
|---|---:|---:|---:|---:|---:|---:|
| All |2955|44|90.49%|64.29%|53.95%|50.20%|
| Without mixed components |139|13|99.29%|84.33%|58.88%|52.31%|
| Greedy disjoint |14|14|93.33%|90.00%|56.67%|73.33%|

Within every triple all three clips belong to different components.
Across trials, omitting a date from all roles leaves at least
18.52 percentage points over level and 24.65 over interval shape.
Omitting a label leaves at least 18.45 and 26.90 points respectively.
In the disjoint subset profile wins 12/14 and level 11/14 before
balancing. Dropping February 1 or 5130 reverses the weighted gain
to −8.33 points. Without mixed components dropping 5560 leaves
six triples and no lead over level. NOISE exclusion changes nothing.

| February 2005 | Queries | Profile | Level | Gap shape |
|---|---:|---:|---:|---:|
| 1 |10|94.73%|92.31%|45.25%|
| 2 |9|68.39%|47.41%|66.61%|
| 3 |19|93.13%|60.42%|65.10%|
| 7 |5|96.61%|60.21%|46.60%|
| 18 |1|99.58%|61.11%|46.20%|

## Sensitivity checks

[Joint assignment](id-audioassignment.md) matches both catalogue names in 482 of 485 combinations. Only four disjoint quartets fit. All use January 23 and at least one recording component with more than one label.

[Date-block permutations](id-audioholdpair.md) provide no informative null on the fixed comparisons. Only four of 9,216 assignments preserve the comparison graph, and none changes which example matches the query.

[Overlapping pulse windows](id-audiotagbias.md) can be removed in 378 quartets without changing a retained decision. Replacing a profile with an alternative from the same recording component can change 25 of 210 decisions in a separate sensitivity check. No quartet avoids all mixed-label components.

[Reference timing audit](id-audiotimebias.md) finds no shared clock for any of the 279 earlier reference pairs, including the 87 within 3 dB. Recording-time proximity cannot be controlled on these trials.

[Excluding mixed-label components and shared pulses](id-audiocleanlink.md) leaves 109 triples and at most six disjoint decisions. The exact date- and label-balanced profile advantage over level spans −18.75 to +50 percentage points. All maximum sets require label 5560.

[Same-recording alternatives](id-audiosharedref.md) yield 73.42% for profile versus 58.33% for level across 71 comparisons using eight reference pairs. Removing February 3 reverses the lead. All involve 5560.

[Matched reference substitutions](id-audiocontrast.md) reduce the separate-versus-shared gap to 12.66 percentage points on common queries and label pairs. Omitting January 23 reverses its direction.

[Strongest lag alone](id-audiospecific.md) scores 92.84% versus 90.67% for the full profile. The ordering reverses on the 109 unmixed triples. After aligning and deleting the maximum, the remaining shape does not beat the matched shift control.

[Leaving out one pulse per clip](id-audiopeakstable.md) changes the strongest lag on 35 of 405 deletions. The lag lead over profile narrows to 0.37 percentage points. On the unmixed panel profile leads after every supported single-date and label omission.

[Whole-clip peak search](id-audioblindpulse.md) recovers all five marks in four of 43 query clips. When applied to both queries and references it leaves 73.36% for peak lag and 76.53% for profile.

[Tracking unmatched picks](id-audioblindorigin.md) links 23 of 130 extra query peaks to a different catalogue label within 88 samples across all tied alignments. Only one matches exactly. These links cannot identify the emitter.

[Supplying the series duration](id-audioblindspan.md) yields 97 of 215 marks versus 85 across whole clips. Centering the window with the same known width reproduces every endpoint-informed choice. Of 130 unmatched peaks, 95 were inside the series.

[Historical median width](id-audiopriorspan.md) recovers 81 of 215 marks. Centering beats uniformly random placement on these pre-cut files. All 43 durations equal the annotated series plus one second within one sample.

## Scope and replay

Of 186,899 possible earlier same-date alternatives, 181,466
pass spacing and component checks. Matching category leaves
20,881, with no further count loss. Requiring all durations
within a 1.10 ratio leaves 2,955. Each candidate pair contains
exactly one earlier example bearing the query label. Compare
uncentered profile cosine against closeness of mean click dB,
S01 interval shares or duration. Average over candidate examples
per earlier date and rival label, then equally over these cells,
queries per label, labels per test date and test dates. This
extends audiopairs beyond paired channels, conditional on known
labels and screened audio. Shared recording conditions and
acoustically informed labels can contribute. No independent
source identification follows.

[Code](id_audiolink.py) · [Support](id-audiolink-support.csv)
· [Triples](id-audiolink-triples.csv) · [Omissions](id-audiolink-summary.csv)

Run `OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_audiolink.py ../inputs`
with S01/S07 (Sharma et al., Paradise et al. and DSWP, CC BY 4.0). Provide S01 DominicaCodas.csv under `../inputs/S01/` and S07 WAVs 1–362 under `../inputs/S07/`. Use Python 3.11, NumPy 2.4.6 and SciPy 1.17.1. Save [#2141 edges](https://github.com/DenisSergeevitch/whales2human/blob/8bd0d92fd00838201f765672404c3e37e4e1ff49/experiments/id-pcmfolds-edges.csv), [#2144 anchors](https://github.com/DenisSergeevitch/whales2human/blob/8bd0d92fd00838201f765672404c3e37e4e1ff49/experiments/id-sharedmarks-anchors.csv) and [#2534 components](https://github.com/alitsvin/whales2human/blob/9b268fb332c15303455960873776184ffd7c496f/experiments/id-audioindependence-components.csv) by original name under `../inputs/`.
The component partition matches #2141 and the profiles match
the stored #1754 features within 1e−12.
