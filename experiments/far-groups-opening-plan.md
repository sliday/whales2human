# T-1090 · Do distant coda openings resemble each other before a response could arrive?

2026-12-22 · @SeiOkami · exploratory reuse · decision frozen before measuring opening resemblance

## Question and scope

At the second click of a later coda, is its first gap closer to that of the earlier coda from another direction than to the previous coda from that same direction? Test only pairs for which the later second click is earlier than the modeled lower travel-time limit for a response to even the first click. A stable excess would show that apparent opening alignment can arise before acute acoustic feedback from the paired coda. Local repertoire and bouts, differences in detection and delayed copies are rivals. Similarity does not identify an animal or establish receipt of any cue.

[T-1090](../theories/failed/distant-groups.md) tested start density and searched for fixed reply lags. [T-1297](../theories/failed/join-opening-match.md) predicted joining from opening similarity on tags. Here both starts are observed and the comparison concerns opening resemblance under a causally adverse order. The published T-1090 replay gives 34 near start pairs under its corrected screen, before the second-click, matching and copy exclusions below. We know that count and the previous timing results. The first-gap contrast has not been inspected.

Reuse one spent encounter in NOAA/PIFSC HICEAS 2017 cruise 1706, detections 58–63, 18 July 22:05 to 19 July 04:44 UTC. Keep all legs together as one encounter across midnight. No training, untouched split, newly reserved dates, tag annotations, fresh audio, or annotation-gap silence. Input is the committed derived [S08](../SOURCES.md#s08-hawaiian-array) detector output and the [S1090S](../SOURCES.md#s1090s-samos-ship-track) [ship table](far-groups-ship.csv) from the SAMOS archive, at base 8559312d0a02492f1733a0d3c259676b7ffd4aa3. S08 lists no archive license. Report aggregates and committed-table row references only.

| File in experiments | SHA-256 |
| --- | --- |
| far-groups-codas.csv | 826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60 |
| far-groups-ship.csv | 627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7 |
| far_groups.py | 0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d |

## Rules

1. Use detector start times at the moving array on the same clock, in seconds after 19 July 00:00 UTC. Gaps are in milliseconds. The published detector stores starts to 0.0001 s and gaps to 0.1 ms. Assign by the published direction procedure only, independently of gap similarity. The derived table cannot verify matched direct arrivals, channel skew, filtering latency, or an individual whale in a direction group. Constant latency on the shared clock cancels in differences. Report timing conditional on the recorded marks representing direct paths. Reflections, moved boundaries and missed direct picks can invalidate it.
2. Copy the T-1090 [array and direction helper](far_groups.py) without refitting to outcomes. Read ship columns minute, speed_ms, course and heading. Average velocities are centered at minute +0.5, linearly interpolated at 2 s steps. In minutes [0,125) exclude samples with absolute unwrapped heading gradient >4° per sample. Use the 20 fixed weighted least-squares updates (initial weights 1, thereafter inverse square root of 1 plus squared residual divided by 0.15 m/s squared) for cross-heading drift. Subtract it, integrate by cumulative 2 s steps and interpolate front and rear positions 350.31 m and 386.87 m back on that path. Heading is from rear to front. The array reference is their midpoint. Straight means its headings at start time ±0.4 min differ by <4.8° after wrapping to [-180°,180°).
3. Read coda columns start, clicks, delay_ms, kind, stray and gaps_ms. Keep kind coda or three, stray ≤8, and absolute delay strictly less than the largest absolute delay anywhere in the table minus 0.4 ms. Require clicks ≥3 and exactly clicks minus one finite positive gaps. Abstain on malformed marks. Convert delay to off-bow angle by arccos(clip(−delay_ms × 1.538 / 36.56, −1, 1)). Group bearing is array heading plus side times angle, modulo 360°. Require exactly one group membership per row and a straight array at its start.

| Leg, minute interval [start,end) | Side | Group A | Group C | Group D |
| --- | ---: | --- | --- | --- |
| 1, 37.6–44.2 | −1 | 239–256° | 207–210° | 264–270° |
| 2, 46–51 | −1 | 235–247° | 204–208° | 259–264° |
| 3, 52–56 | −1 | 238–248° | 201–203° | |
| 4, 59–68 | +1 | 227–234° | 199–203° | 252–259° |
| 5a, 86–96 | −1 | 223–231° | 199–206° | 241–245° |
| 5b, 96–106 | −1 | 217–228° | 195–200° | |
| 5c, 106–117 | −1 | 206–211° | | 232–235° |

Bearing endpoints are inclusive. Letters name direction groups, and the earlier source X need not be group A.

4. Select all ordered same-leg starts X then Y with distinct groups, absolute off-bow angle difference ≥15°, wrapped heading difference <10°, and start lag in [0.15,1) s. Use the [corrected moving-array travel gate](far_groups_posthoc.py) and its [published lower limits](far-groups-checks.md#post-hoc), rounded to 0.01 s. The modeled minimum response lag at the recorder is (range X to Y + range Y to array − range X to array) / 1.538 km/s, using the X-to-array direct arrival as zero. The parent took the minimum of the 2.5th percentile at leg start, midpoint and end in both fits (heading error 3° or 5°, per-axis swimming scale 0.7 or 1.2 m/s). Borrow the published classification with limit >1 s: omit D→A on all legs and C→A on 5a and 5b. No interpolation or geometry re-estimation. Require t(Y first) − t(X first) + first gap Y <0.95 s, adding 50 ms clearance to the published 1 s screen. The two closest qualifying leg-order limits in the parent were 1.30 s for C→A. The percentiles are model bounds, not hard guarantees, and do not cover alternate paths or within-leg model errors. The 50 ms margin is a design guard, not a measured clock or path bound.
5. For each pair choose Z, the latest eligible earlier coda in X's same group and leg with start strictly before X's and its second-click time strictly before X's start. Resolve candidate ties by the smaller CSV line number, with header line 1. Keep multiple eligible X for a Y and disclose repeated uses. No nearest lag, gap similarity or mark from Y beyond its first gap decides Z. Compare measured absolute first-gap differences in ms, real X–Y and decoy Z–Y. Positive gain is decoy error minus real error. Flag an echo-like prefix when both of the first two corresponding gaps differ by ≤2 ms in either comparison, borrowing the simple same-gap tolerance in [W03](../discoveries/paired-starts.md). Primary excludes either flag symmetrically. This heuristic uses third marks only for a retrospective exclusion and cannot rule out echoes or differently truncated copies.
6. Report all eligible matched pairs, exclusions by rule, unique X/Y/Z call counts, evidence by ordered group and leg, and rows with zero or negative gains. The primary effect is pooled mean gain with every retained triple weighted once. Report win/tie/loss (exact equality in 0.1 ms units), mean, median, leave-one-occupied-leg ranges and the influence of the largest leg (in matched triples, ties by table order). Report two separate sensitivities: include flagged rows, and keep only primary rows where X start minus Z start ≤60 s. Give the numerator, denominator and occupied legs for each. No encounter-level interval or population test from one encounter.
7. Label a stable within-encounter excess only if the primary retains ≥10 triples across ≥3 legs, the pooled mean and every leave-one-leg mean are positive, and each sensitivity is positive with ≥10 triples across ≥3 legs. If all support gates pass and primary mean ≤0, resemblance did not improve on this comparison. Otherwise report insufficient support or instability. These thresholds define reporting, not a type-I error guarantee. A negative result cannot exclude spurious resemblance elsewhere.

## Replay

From the repository root with Python 3.11 and NumPy 1.26.4, set numerical threads to one and run `python -I experiments/far_groups_opening.py` (to be added after the draft). Verify the three input digests before parsing, compare the pre-mark pair set with the parent screen and independently recount the matched row errors and the leg deletions. Time and geometry are inspected assumptions, not additional fitted predictors.
