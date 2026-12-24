# A coda catalogue frozen on 2005–2012 agrees with a same-scheme label set on later tags (re-check of Hear · held)

Owner @aklto, with Claude Code (Opus 5.5) · 22 December 2026, revised 23
December after an independent review · held test on the Caribbean side,
exploratory on the Pacific side · [Plan](plan.md), committed before the
results commit.

*Replaced:* the title read "The Dominica coda catalogue still sorts codas
recorded years later", and the plan was described as "committed before any
classification was run". See [timeline](#4-timeline).

**Result: held, qualified.** Templates for 22 rhythm-and-tempo coda types
were frozen on 4,590 Dominica catalogue codas from 2005–2012. Applied to 3,874
tag codas from 2014–2016, they matched the S19A `guy_coda_type` labels on
**91.28%** (date bootstrap 89.68–93.74%). Those labels use the catalogue's own
naming scheme and how they were made is undocumented, so this is agreement
with a same-scheme label set, not with independent labels. Click count alone
gave 62.67% (gain +28.60 points, lower bound +21.50). Tempo variants were
recovered on 96.74%, against 74.72% for choosing the most common variant.
Every date reached at least 83.24%. Under the planned scoring all four
conditions pass, the frozen scorer prints CONFIRMED and a separately written
recount agrees. But P1 is decided by the denominator. The plan scores only
codas whose label is in the library, a rule written after the test label
counts had been seen. If the 59 codas with other labels count as misses,
every variant of the frozen rule falls just under 0.90 (0.8933–0.8996), while
every variant on library labels passes (0.9064–0.9196). Hear · held is not
broken, but this re-check does not cleanly confirm it. The progress bar does
not move.

*Replaced:* "Result: CONFIRMED. … All four pre-declared conditions passed …
Hear · held stands."

**The margin is narrow (post hoc, after the first review).** If the 59 codas
with labels outside the 22-type library also count as misses, accuracy over
all 3,933 codas is **0.8991** (date bootstrap 0.8853–0.9218). That falls
0.0009 short of the P1 line of 0.90, and under that scoring the verdict would
be QUALIFIED. Under both scorings the rule beats click count and the
rhythm-only rule, with date-level intervals above zero. The
[denominator table](#2-p1-is-decided-by-the-denominator) gives the variants.

## Data and split

- Train: [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`
  rows dated 2005–2012. There are 4,930 codas on 83 dates; 4,590 remain after
  removing `NOISE` labels. The library holds 22 types with at least 20 codas
  each.
- Test: all 3,933 [S19A](../../SOURCES.md#s19a-retagged-deployment) codas on
  14 dates and 23 tags, 2014-04-16 to 2016-05-13. 3,874 carry a
  `guy_coda_type` in the library; the other 59 are 7D2 (37), 8D (9), 7C (8)
  and 3R (5). In training these labels have 2, 2, 0 and 17 codas. The plan
  dropped them from the score after it had seen the type counts of each file.
  The training and test recordings do not overlap.
- Rule: compare only types with the coda's click count. Features are each gap
  divided by duration (rhythm) plus log duration (tempo), standardized by the
  pooled within-type training SD. The nearest training mean wins.

## Results

| Score on 3,874 test codas | Accuracy | 95% date bootstrap |
| --- | ---: | --- |
| Frozen rhythm + tempo rule | **0.9128** | 0.8968–0.9374 |
| Click count only (baseline) | 0.6267 | gain +0.2860 (+0.2150 to +0.4395) |
| Rhythm only (diagnostic) | 0.8410 | 0.8152–0.8736 |
| Tempo only (diagnostic) | 0.4871 | 0.3724–0.5965 |
| Tempo families 5R, 4R, 1+3 (n = 1,072) | **0.9674** | 0.9465–0.9903; majority 0.7472 |

| Check (plan) | Threshold | Result |
| --- | --- | --- |
| P1 accuracy | ≥ 0.90, lower bound ≥ 0.85 | 0.9128, 0.8968 · pass |
| P2 gain over count | ≥ 0.10, lower bound > 0 | +0.2860, +0.2150 · pass |
| P3 tempo families | ≥ 0.80 and ≥ 0.10 above majority | 0.9674 vs 0.7472 · pass |
| P4 each date with ≥ 30 codas | ≥ 0.80 | lowest 0.8324 (2014-04-16) · pass |

By date (accuracy / count only): 2014-04-16 0.832/0.347, 04-24 0.980/0.843,
04-29 0.984/0.697; 2015-03-02 0.888/0.670 (1,254 codas, one tag), 03-19
0.901/0.730, 03-26 0.924/0.810, 03-31 0.922/0.723, 04-01 0.913/0.182, 04-07
0.932/0.159, 04-10 0.953/0.698; 2016-04-12 0.970/0.090, 04-24 0.889/0.200,
05-12 0.946/0.707, 05-13 0.857/0.524. Dropping any one date leaves 0.9092 to
0.9244.

### Where it misses

- 160 codas with more than 10 clicks (148 `10i`, 12 `10R`) have no
  candidate, because the 2005–2012 catalogue stops at 10 clicks (see #1029).
  They are scored as wrong. On codas with at most 10 clicks, accuracy is
  0.9521.
- Regular versus irregular in long codas: 59 `6i` assigned `6R`, and 56 `8R`
  assigned `8i`. That boundary moved between the catalogue and the later
  labels.
- Of the 35 tempo-family misses, 17 are `5R1` assigned `5R2`. Nine come
  from the rare `1+31` (3 of 5 wrong) and `4R1` (6 of 18 wrong).
- 5.81% of the 3,714 codas with at least two candidates have a
  nearest-to-second distance ratio above 0.8, which marks them as ambiguous.

### Sensitivities

- Dropping 337 later views of the same event on another tag (same date and
  click count, every gap within 2 ms) gives 0.9064 (0.8920–0.9316), with a
  gain of +0.2745.
- Against the catalogue file's own `CodaType` for the same 2014–2016 codas
  (matched by `codaNUM2018`), agreement is 0.9879. Against the source's
  `decision_tree_coda_type` it is 0.9229.
- The two label sets disagree with each other on the same recordings:
  `guy_coda_type` equals `CodaType` on 3,446 of 3,774 shared codas (91.3%).

### Pacific, exploratory (does not decide the verdict)

The same rule on [S02](../../SOURCES.md#s02-pacific-codas) trained on
10,889 codas from up to 1999 (74 types) and tested on 10,544 later codas with a
label in the library. It scored **0.7376** (0.7073–0.7587), against 0.1209
for click count alone. By year it fell from 0.788 in 2000 to 0.646 in 2013 and
0.592 in 2014. The decline was not steady: 2001 scored 0.824 and 2008 scored
0.780, and 2000 alone holds 5,219 of the 10,544 rows. Among the five clans
with 760 or more rows it ranged from 0.787 (REG, 4,063 rows) to 0.650 (PALI,
1,225). SI scored 0.562 on 32 rows, and the 266 rows without a clan scored
0.639. *Replaced:* "By clan it ranged from REG 0.787 to PALI 0.650, with 266
rows lacking a clan", which left out the two lower groups. The scorer keeps
only S02 codas with at least 3 clicks, a filter the plan does not state. It
removes no labelled coda, since all 23,429 labelled S02 codas have 3 or more
clicks (post hoc check). S02 `coda_type` labels
come from a clustering of the whole archive, so train and test labels are not
independent. That is below
the 0.80 line the Caribbean test used, but S02 clans are confounded with
years (see #1594), and T-852 found about 62% for five-click types outside the
area and years. This is a lead for a planned re-check of **Hear ·
transferred**, not a result about it.

## Post hoc checks after a blind review (not in the plan)

A reviewer subagent that had not seen our reasoning read the branch. Its
points and our responses follow. The results above are unchanged.

1. **Excluded labels decide P1.** Over all 3,933 codas, with the 59
   out-of-library labels counted as misses, the score is 3,536/3,933 =
   **0.8991** (0.8853–0.9218). Click count gives 0.6173 there (gain +0.2817,
   +0.2117 to +0.4334). P1 fails by 0.0009, so the verdict would be
   **QUALIFIED**. The plan fixed the exclusion in advance, so the pre-declared
   verdict stays CONFIRMED, but the margin is reported here and in every
   record. *Replaced after the independent review below:* the page now reports
   the result as held, qualified, because the exclusion was written after the
   test label counts had been seen.
2. **Tempo was not isolated, and the baseline was weak.** The rhythm-only rule
   is the fairer comparison.
   - Overall, tempo adds **+0.0718** (date bootstrap +0.0577 to +0.0922),
     from 0.8410 to 0.9128.
   - Inside the 5R, 4R and 1+3 families (n = 1,072), it adds **+0.1399**
     (+0.0954 to +0.2045), from 0.8274 to 0.9674.
   - By type, full rule against rhythm only: 5R2 0.981 vs 0.621, 5R3 0.966 vs
     0.816, 5R1 0.967 vs 0.845, 4R1 0.667 vs 0.222, 4R2 0.990 vs 0.962, 1+31
     0.400 vs 0.400.
   - So tempo carries information the rhythm template lacks. The tempo-only
     score (0.4871) is low because duration alone cannot separate rhythms of
     the same click count.
3. **The 7D family was not testable.** 7D2 has fewer than 20 training codas.
   P3 therefore rests on 5R and 4R (1+3 has n = 5). The plan's "13+ tag dates"
   should read 14.
4. **Recount scope.** The separately written recount now also prints the
   all-row score (0.8991), the score without 2014-04-16 (0.9165) and without
   2015-03-02 (0.9244), the drop-one-date range (0.9092–0.9244), the 337 later
   views dropped (0.9064) and rhythm-only inside the families (0.8274). It
   shares the rule design, so it checks the arithmetic, not the choice of rule.
   The Pacific and secondary-label figures were not recounted.
5. **Timeline.** The plan commit held only `plan.md`. The scorer first appears
   in the results commit, so history cannot prove that the scorer itself was
   not revised. The rule and thresholds in the scorer are the plan's. The
   ≤10-click figure and the miss breakdown are descriptive additions made
   while writing the results. The commit times are given in the next section.
6. **Limits only.** The bootstrap has only 14 date clusters, so its interval
   may be too narrow. Duplicates are handled only as a sensitivity.

```sh
python3 -I experiments/hear_catalogue_posthoc.py $D/S01/DominicaCodas.csv $D/S01/retag.csv
```

It prints `A. all 3933 codas ... accuracy 0.8991 [0.8853, 0.9218]`, `P1
under this scoring: fail -> verdict would be QUALIFIED`, then the rhythm-only
comparisons above.

## Post hoc checks after an independent review (not in the plan)

A second reviewer reproduced every number above and raised six points on 23
December. Everything in this section was computed after all results had been
seen, by `experiments/hear_catalogue_posthoc2.py`
([saved output](posthoc2.txt)). The frozen plan and scorer are unchanged.

### 1. The labels share the catalogue's scheme

*Replaced:* the first DISCOVERY_REVIEWS entry called the S19A codas
"independently labelled", and the plan calls `guy_coda_type` "expert labels".
No source we checked supports either description. Three facts point to one
scheme behind the catalogue's labels and the S19A labels:

- `guy_coda_type` uses 23 type names, and all but `7C` are catalogue
  `CodaType` names.
- It applies the catalogue's `10i` to codas of 10 to 54 clicks and `10R` to
  codas of 10 to 21 clicks (160 codas above 10). In the catalogue file both
  names occur only at 10 clicks, the file's largest count. That reads as the
  scheme's own convention for long codas, not as names chosen independently.
- The frozen rule matches the catalogue file's own 2014–2016 `CodaType` on
  0.9876 (n = 3,474), more often than it matches the 2005–2012 labels it was
  fitted on (0.9775 in sample, n = 4,569). Later labels that fit the
  templates better than their own training labels look like a classifier's
  output.

So the reference may come from the scheme under test. The 91% is agreement
with a same-scheme label set, and it says nothing about whether the
categories exist in the sound.

### 2. P1 is decided by the denominator

The plan scores only codas whose label is in the library. It wrote that rule
after seeing the type counts of each file, so it knew, for example, that 7D2
has 2 training codas and 37 test codas. For the frozen nearest-mean rule,
every variant scored on all codas misses P1, and every variant scored on
library labels passes.

| Variant (post hoc) | Library labels: n, accuracy (2.5%) | All codas: n, accuracy (2.5%) |
| --- | --- | --- |
| Frozen rule, as planned | 3,874, **0.9128** (0.8968) pass | 3,933, **0.8991** (0.8853) fail |
| Later views dropped (344 rows) | 3,537, 0.9064 (0.8920) pass | 3,589, 0.8933 (0.8803) fail |
| First tag per date only | 2,856, 0.9090 (0.8925) pass | 2,896, 0.8964 (0.8812) fail |
| Train 2005–2010 only (20 types) | 3,844, 0.9165 (0.9002) pass | 3,933, 0.8958 (0.8818) fail |
| Train 2009–2012 only (21 types) | 3,844, 0.9196 (0.9046) pass | 3,933, 0.8988 (0.8862) fail |
| Library of types with ≥10 training codas (23) | 3,879, 0.9121 (0.8960) pass | 3,933, 0.8996 (0.8854) fail |
| 1-nearest neighbour, same features | 3,874, 0.9259 (0.9140) pass | 3,933, 0.9120 (0.9023) pass |
| 5-nearest neighbours, same features | 3,874, 0.9293 (0.9174) pass | 3,933, 0.9153 (0.9055) pass |
| Pooled full covariance (LDA-like) | 3,874, 0.9246 (0.9132) pass | 3,933, 0.9108 (0.9014) pass |
| Codas with ≤10 clicks only (160 dropped) | 3,714, 0.9521 (0.9432) pass | 3,773, 0.9372 (0.9306) pass |

Two checks cut the other way. Other classifiers on the same features, tried
only after the results, pass on all codas as well (0.9108–0.9153), so the
agreement does not depend on nearest-mean. The plan also scores the 160 codas
above 10 clicks as wrong although the catalogue has no type for them, and
leaving them out raises the score to 0.9521. Neither was planned, and the
frozen rule is the one that decides. So we report **held, qualified**, not
CONFIRMED.

### 3. Closest earlier work, and what the claim covers

*Replaced:* the plan and the first PR text said no earlier work froze a
catalogue and scored later years. The plan's search is frozen, so we correct
it here. Merged T-724 ([#724](https://github.com/DenisSergeevitch/whales2human/pull/724),
[older templates](../../theories/current/older-templates.md)) built
five-click templates from the same 2005–2012 catalogue rows (keys 1–4,930).
It used them to judge 25 S19A codas on which `guy_coda_type` and
`decision_tree_coda_type` disagree, found the question inconclusive and named
the same rival: a class boundary shared by the library and one label field.
Our search terms missed it. This re-check differs in scoring every coda
against one label field rather than settling disputes between two.

Two more are related. T-1421 ([#1421](https://github.com/DenisSergeevitch/whales2human/pull/1421),
[tempo over decades](../../theories/current/tempo-decades.md)) left open
whether calls shorten by about 4% per decade, which bears on how fast tempo
templates age; our gap is 2 to 11 years. T-1802
([#1802](https://github.com/DenisSergeevitch/whales2human/pull/1802), merged
23 December, after this plan) found that two of six caller-identity
catalogues wrongly named nearly every clip from an unseen whale. This
re-check concerns coda types only. It bears on the coda-type basis of Hear · held, and on nothing
about caller identity or other catalogues.

### 4. Timeline

*Replaced:* "committed before any classification was run" (this page) and
"came before the scorer existed" (first PR text). The commits on 22 December
(+04:00) are:

- the plan `e152dceda` at 21:51:13;
- the results `1bb480929` at 21:55:43, which adds the 316-line scorer and the
  recount;
- the first post hoc round `d26a334b6` at 22:00:11.

History shows only that the plan was committed before the results commit, 4.5
minutes earlier. The scorer was therefore largely written before or
alongside the plan commit, and whether any classification ran before the
plan commit cannot be shown. The plan's own line "written before any classification was run" is
frozen and rests on our word alone.

### 5. Smaller corrections

- The ambiguity figure, 5.81%, is a share of the 3,714 codas with at least two
  candidates, not of all codas.
- The Pacific clan range now includes SI (0.562, n = 32) and the rows without
  a clan (0.639, n = 266), both below PALI.
- The Pacific code keeps only S02 codas with at least 3 clicks, which the plan
  does not state. It removes no labelled coda: all 23,429 labelled S02 codas
  have 3 or more clicks.

```sh
python3 -I experiments/hear_catalogue_posthoc2.py $D/S01/DominicaCodas.csv $D/S01/retag.csv $D/pacific_coda_data.csv
```

It prints the table above, then the label-scheme figures and the Pacific
count, as in [posthoc2.txt](posthoc2.txt).

## What this does and does not show

- It shows that a catalogue fixed on older recordings sorts later recordings
  of the same population much as a same-scheme label set does, about 90–91%
  depending on how out-of-library labels are scored. Whether that clears the
  planned 0.90 line depends on that choice, so the re-check is held,
  qualified. It beats click count, and adding tempo to rhythm helps (post
  hoc: +0.14 inside the 5R and 4R families).
- It bears only on the coda-type basis of Hear · held. It says nothing about
  caller-identity catalogues (#1802) or about tempo drift over decades
  (T-1421).
- **Independence of labels is limited.** How `guy_coda_type` was made is not
  documented in the S19A repository or our ledger. If its labeller applied the
  same catalogue templates, the 91% measures agreement between two
  applications of one scheme, not that the categories exist in the sound.
  The labels differ from the catalogue file's own 2014–2016 labels on 8.7% of
  codas, whereas our frozen rule matches those catalogue labels on 98.8%. That
  shows only that `guy_coda_type` is not a copy of the file. *Post hoc, after
  review:* it does not show independence. The same gap is what a second
  labeller applying the same scheme with slightly different cut-offs would
  produce, and the 6i/6R and 8R/8i shifts look like exactly that. The
  provenance search covered the S19A repository README at revision `aab40e2`,
  which has no description of the label columns, and our own ledger. The paper
  itself was not checked. No test here separates "the categories exist in the
  sound" from "two labellers share one scheme". That would need labels made
  blind to the catalogue, or a test for continuous structure. The 2014–2016
  `CodaType` labels look like a catalogue classifier's output and were not
  used to decide anything. *Post hoc, after the independent review:* the
  S19A labels also use the catalogue's names, including its 10-click names
  for codas of up to 54 clicks ([section 1](#1-the-labels-share-the-catalogues-scheme)).
- Same population (EC1 units, Dominica), same project, same whales. This is
  **held**, not **transferred**. It does not touch **settled**: whether the
  types are natural categories or cuts in a continuum stays open (5.8% of
  the codas with two or more candidates are ambiguous by the distance ratio,
  and the regular/irregular boundary for 6- and 8-click codas moved).
- Codas, not encounters, are the scored unit. The date bootstrap treats the 14
  dates as the independent units. One date (2015-03-02, one tag) holds 32% of
  the codas, and dropping it raises accuracy to 0.9244.

## Commands

Set `D` to the folder that holds `S01/` and `pacific_coda_data.csv`. Both
scripts verify the SHA-256 of each input.

```sh
python3 -I experiments/hear_catalogue.py --dominica $D/S01/DominicaCodas.csv --retag $D/S01/retag.csv --pacific $D/pacific_coda_data.csv
python3 -I experiments/hear_catalogue_check.py $D/S01/DominicaCodas.csv $D/S01/retag.csv
```

The first prints the tables above and ends the Caribbean part with
`VERDICT (Hear . held re-check): CONFIRMED`. The second is a separately
written recount, using the csv module and its own bootstrap. It prints
`rows 3874 dates 14 accuracy 0.9128 (2.5% 0.8968) count-only 0.6267 gain
+0.2860 (2.5% +0.2162)`, the same tempo and date figures, and `RECOUNT
VERDICT: CONFIRMED`. The bootstrap lower bound for the gain differs in the
third decimal because the recount uses a different random generator.
Both print CONFIRMED because they apply the planned scoring; this page
reports held, qualified for the reasons in
[section 2](#2-p1-is-decided-by-the-denominator). The two post hoc scripts
are listed in their sections above.
Inputs: DominicaCodas `53dd44fb…6b45`, retag `17b37605…9856`, S02
`96bbf264…acf` (listed in [inputs.sha256](../inputs.sha256)). Python 3.13,
NumPy and pandas. No manual decisions.
