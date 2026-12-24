# Vessel noise, spectral consistency and the stability of paired coda marks

Whales2Human · 22 December 2026 · @eugeneasib with OpenAI Codex

T02 · [S19A](../../SOURCES.md#s19a-retagged-deployment) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S82R](../../SOURCES.md#s82r-recording-identifiers) · [Replay and file guide](../../experiments/mark-quality/README.md)

## Scope and verdict

Can observation quality explain the pitch contrast in [#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112)
and its matched follow-up? The noise exposure of those 51 external pairs
is unavailable. We audited nearby time marks on paired tags and, separately,
the reproducibility of spectral labels on wearer codas with actual noise
classes. The pre-specified movement test had insufficient date coverage.
Binary label disagreement missed its five-point criterion. A further
check reproduced the published association for multiple minority clicks.
When comparisons required the same REC identifier, the association was less consistent.
All analyses use previously seen deployments. Agreement across programs
checks computation only. No test establishes hearing, intent or a causal
effect of vessels on behavior.

[Paired-mark plan](../../experiments/mark-quality/visibility-plan.md) and
[label plan](../../experiments/mark-quality/label-plan.md) were committed locally before those
contrasts were scored. No external preregistration. The class composition,
click-level model, gap tolerance and April trace are additional diagnostics.
They do not change either planned decision. Date omissions describe
sensitivity. Their ranges are not confidence intervals. Whales, dates,
neighboring calls and tags can share acoustic events and noise conditions.

The related [#345](../current/ship-noise-vowel-audit.md) analysis
motivates checking depth. [#655](mark-visibility.md) studied a prior receiver
class. Here we test annotation consistency, with no prospective listener
prediction. All 12 dates in the mixed model were reused. They cover 16, 24 and 29
April 2014, 2, 19, 26 and 31 March 2015, 1, 7 and 10
April 2015, 24 April and 13 May 2016. Grouped analyses retain only dates
with both levels within at least one group. Treat all views as dependent.

## Three different outcomes

### 1. Are there at least two clicks of each spectral type?

This is a post hoc reproduction of the published outcome, specified in
[the click analysis](../../experiments/mark-quality/click-plan.md) after the full-coda test.
[Diamant et al. (2026)](https://doi.org/10.1016/j.ecoinf.2026.103881)
report a noise coefficient of 0.79 for at least two mismatching clicks.
On all 1,375 CSV rows, mismatchN equals the smaller of the two counts
of a and i in autovpkcodastr. Thus a tied 3/3 coda qualifies. Automated
autovbycoda is '?' exactly when this count exceeds zero. Excluding '?'
would eliminate every positive example of the published outcome.

Of 1,375 unique workbook links, 31 lack a binary audio noise class and
a further 230 lack a binary human category. For the remaining 1,114,
47/758 (6.20%) at URN 0 and 33/356 (9.27%) at URN 1 had at least two
minority clicks, a crude difference of +3.07 percentage points. The
audio flag covers a five-minute window on either side of a coda. We used
the audio classification, without adding AIS. It gives no instantaneous
receiver SNR. The observation can depend on the signal, propagation,
sensor placement, detection, or spectral classification.

We fit a logistic model with fixed intercept, URN and manual i vs a,
plus a Gaussian random intercept for the 13 whale labels. All were named.
Nine had both URN levels. We integrated over the random intercept using
200- and 400-node Gauss–Hermite quadrature. Beta was 0.78686, SE 0.26765,
conditional odds ratio 2.196, approximate 95% model Wald interval
1.30 to 3.71. An independent first-order Laplace implementation gave
0.78593 and OR 2.194. This close numerical replication concerns the same
source observations. The model omits shared excerpt, date and exposure
dependence. The odds ratio is conditional and is not a risk ratio.

Dropping any single whale left beta between 0.414 and 1.117. Dropping
one of 12 dates left 0.414 to 0.945. Seven CSV click strings differed in
length from the workbook click count. Omitting them gave beta 0.781 with
the same grouped difference to the precision shown. See the replay outputs
`clicks.json` and `laplace.json`.

We also used a different estimand. Within the same date, tag, human class
and exact workbook click count, subtract the fraction at URN 0 from that
at URN 1. Require both levels. Average equally across groups within a date
and across dates. For 903 codas, 27 groups and eight dates, this gave
+5.80 points (leave-one-date-out +3.73 to +6.91). Seven dates contributed
at least five comparable codas per noise class. Restricting further to the
same REC left 280 codas in 12 groups on five dates, only three with five
per class. The difference was +1.82 points (−0.28 to +2.55), turning
negative without March 2, 2015. Separately adding 20 m depth bins instead
of REC left 150 codas in 10 groups on three dates, only two with five per
class. The difference was −3.47 points. These subsets change composition
and support. The sign change cannot isolate a depth effect.

### 2. Do humans and automation give the same label to the entire coda?

This planned outcome concerns the 938 codas with both binary labels,
excluding 176 automated '?' calls among the 1,114 above. Frequencies
of disagreement were 31/639 (4.85%) at URN 0 and 10/299 (3.34%) at URN 1.
After grouping as above, 552 and 214 comparable codas in 23 groups on
eight dates yielded +2.04 points with six adequately represented dates.
Deleting one date gave −0.84 to +4.20 points. The target required +5
overall and on each omission, positive excerpt and depth contrasts and
at least four dates with five observations per class at each level.
Same REC gave +2.57 points on five dates (three adequate). Separate
depth matching gave −0.28 points on three (two adequate). Treating '?'
as disagreement gave +4.91 points, changing sign without April 10.
Retire the five-point robustness prediction. Neither annotation supplies ground truth.

[Composition check](../../experiments/mark-quality/composition.md), prompted by the results.
All 41 disagreements were human i versus automatic a. The human i fraction
was 37.87% without and 17.73% with marked noise. Applying both groups'
rates to the same pooled class mix changes the unweighted difference
from −1.51 to +1.91 points. Within manual i alone, crude disagreement
was 31/242 vs 10/53, and the grouped difference was +7.98 points for 249
codas on seven dates. Only three dates had five per class and removing
April 1 gave −1.80 points. Treating '?' as its own outcome among all
manual a/i codas gave +3.87 points, range −2.72 to +6.81.
See `labels.json`, `label_check.txt`
and `composition.json`. Class composition, recording bias and
true vocal differences can coexist. This outcome cannot assess missed calls.

### 3. Can the other tag supply a complete matching pattern?

Of 3,933 S19A rows, 3,932 linked to S82R and 1,391 had a binary URN.
No external rows had such a label. All 102 rows from the 51 original pairs
linked, none with a known class. Missing exposure was never set to zero.
[Prior work](https://github.com/DenisSergeevitch/whales2human/pull/655)
motivates checking overlap within recording excerpts. For wearer calls
with known class on A, the full hit rate on B differed by +2.56 points
(URN 0 minus 1 on A) after balancing date and click count. Of 53 vs 26
available queries only two dates had three per class after matching.
Requiring the same two REC identifiers left zero comparable groups.
This does not assign A's noise to B.

On April 29, 2014, March 19, March 31 and April 1, 2015, designate the
alphabetically first tag A, the other B. Among 294 external A marks of
5–40 clicks with positive intervals, 103 had usable flanks and sensor
coverage. Project the B time from two unique surrounding patterns on
the same excerpt pair 1–60 s away and agreeing within 100 ms in offset.
The query itself supplies no timing anchor. The flank search uses both
past and future records and requires successful neighbors, a strong
selection condition. All 103 had a B start within 100 ms, 102 the same
click count, 83 the full pattern at a 2 ms per-gap tolerance and 59 an
external full match. Twelve windows had multiple starts. None had multiple full matches. Neither 5 s time shift yielded a full hit. These are
conditional proportions. A nearby start may belong to a different coda.

Use the RMS norm of consecutive three-axis acceleration changes over the
two seconds ending 0.2 s before the projected B time. Pair queries from
one date, excerpt pair, click count and role, at least 2 s apart on both
tags, with at least a 1.5-fold movement difference. Contrast a full hit at
lower movement minus a full hit at higher movement, averaging pairs
within group, then groups within day, then days equally. The 230 dependent
comparisons used 80 distinct queries in 14 groups. Difference −8.14 points.
Reversing the tags changed the query set and gave +10.25 points from
99/122 queries and 235 comparisons, −1.81 without April 29. Each direction
had only two dates with at least five contributing queries. Three were
required. Do not pool the directions or use the pair count as sample size.
See `visibility.json` and
`motion_check.json`.

## Consequences for joint motion selection

[Fixed-query diagnostic](../../experiments/mark-quality/visibility-addendum.md). Holding the
same 103 queries and flank-based clocks fixed yielded 78, 83, 97 and 98
full hits at 1, 2, 5 and 10 ms. At 2 ms, 57 passed the original alignment
rules, 28 intersected the final original 51. The two samples differ. The projected times cannot establish caller identity, exclude echoes or establish direct-path arrival.

[Full reselection](../../experiments/mark-quality/tolerance-addendum.md). Redo uniqueness,
wearer alternatives, alignment, 8 s thinning and movement controls under
each tolerance. The new samples contained 49, 51, 55 and 22 pairs, keeping
47, 51, 31 and 9 of the original 51. Of the original 41 with controls,
37, 41, 22 and 8 remained eligible, as counted in tolerance_check.txt.
The JSON field eligible_intersection instead intersects each eligible sample
with all 51 original anchors. The distinction matters at 10 ms.

At 1 and 2 ms there were 13/39 and 14/41 joint pitch hits. Equal-day
advantages were +25.83 and +27.64 points, falling to +1.11 and +3.52
without April 1. Both missed the [ten-point rule](../../experiments/matched-settling-plan.md).
At 5 and 10 ms there were 13/36 and 6/19 hits, +4.91 and +31.20 points
on only three dates. These are under-supported. No variant passed.

On April 1 S19A lines 2637 and 2728 differed by at most 0.4515 ms per
gap. At 2 ms each had one external partner. At 5 ms they had four and
six, respectively, and wearer alternatives also appeared. The closest
extra external alternative was 61.9199 s from the original counterpart
on its tag. Whole-day acoustic uniqueness rejects the pair before the
time check. This exposes sensitivity of inclusion and does not disprove
the match. See `april.json`, `tolerance.json`,
`tolerance_check.txt` and `diagnostic.json`.

On new encounters, synchronize the clocks from independent landmarks
before testing local ambiguity. Retain all candidate counts and compare
blind annotation of raw audio with calibrated signal and background
levels on each receiver. That would address the missing exposure directly.

## Credits and replay

[Local replay](../../experiments/mark-quality/README.md) links to the pinned inputs. No original data are
redistributed. S19A uses Dominica Sperm Whale Project observations and the
[Assayag, Gero, Paradise and Diamant annotations](https://doi.org/10.1080/09524622.2026.2684665).
S06 v2 uses [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen
(2024)](https://doi.org/10.1242/jeb.246442), [data](https://doi.org/10.17632/msvscjgtfp.2),
CC BY 4.0, processed here as derived depth and movement measures.
S82R uses [Diamant, Gruber, Gero and Beguš](https://doi.org/10.1016/j.ecoinf.2026.103881)
and their [Project CETI release](https://github.com/Project-CETI/Database-for-ship-noise/tree/3c0fe9dc49c08c315995ae92e4de9045e07f2b82).
The original [code subset](https://github.com/DenisSergeevitch/whales2human/tree/f61add1392b8f38fd63c186e2ada2168f75f423a)
uses the MIT license. Additional selectors, sensitivity scripts and
independent reimplementations are provided under the same license.
