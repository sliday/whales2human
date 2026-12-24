# Design: does the one-way sharing of dialect codas in the Mediterranean survive when linked groups, not group-days, are counted?

Written 23 December 2026 by the research architect (Claude Fable 5.2), against `origin/main` at 4ba6d7d26 and pull request titles up to #2120. Short name: `med-asymmetry`. **The deciding comparison has not been computed by anyone on our side.** What was already known or follows from published numbers is listed in section 14.

> Note added after the score (23 December 2026); nothing below this note was changed. The plan was frozen in commit ef57a0c38. Working files it names are here as follows: the controls of section 8 are `controls_*.py` with results in [controls.tsv](controls.tsv); the first and second programs are `first_*.py` and `second_*.py`; commands are in [REPLAY.md](REPLAY.md). The critique and structure reports (`med/critique/`, `med/structure/`) were working notes and are not in the repository; what they established is restated in sections 5, 8 and 14. Result: [T-2168](../../theories/current/med-asymmetry.md).
>
> Clarification added in review (23 December 2026, asked by @siriusfreak). In section 5, "drop `UNK`" means: remove the suffix `UNK` as a whole before splitting at capital letters, so `KeriUNK` gives Keri and `PylosUNK` gives Pylos. Both programs did this, and only this reading gives the 15 names and 11 clusters that section 5 requires. Split letter by letter, the leftover U, N and K would join Keri to the Pylos group, giving 10 clusters, D = 9/70 and p = 0.178, "not established".

Status: DRAFT 3, for the owner's go-ahead. Draft 1 was reviewed by an independent critic (`med/critique/critique_report.md`), who then checked draft 2; the controls were run on made-up data (`med/controls/controls_report.md`). The changes are listed at the end.

## 1. Question

When eastern Mediterranean sperm whale recordings are grouped by linked social units and western ones by research cruise, do eastern groups still contain the western dialect's identity codas more often than western groups contain the eastern ones?

For someone new to whales: sperm whales exchange short click patterns called codas. A 2026 paper sorted Mediterranean recordings into two dialects. In the western one a slow four-click pattern stands out; the most distinctive eastern pattern is a fast four-click one. Each dialect has three "identity" coda types: for the western dialect a three-click type and two slow four-click types, for the eastern one two fast four-click types and an eight-click type. The paper counted group-days (all codas of one group on one day) and found western identity codas on 15 of 42 eastern group-days, but eastern identity codas on only 2 of 26 western group-days. It read this as a sign that the slow dialect is the older one. Many of the eastern group-days are the same few social units recorded again and again. We ask whether the difference is still there when a group counts once.

## 2. The claim tested

Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis & Rendell 2026, *Dialect variation in Mediterranean sperm whales shows evidence of cultural evolution in an isolated population*, Proc. R. Soc. B 293:20260165, doi:10.1098/rspb.2026.0165. Open copy read in full: https://pure.mpg.de/rest/items/item_3717299_1/component/file_3717300/content . Supplement read in part (Table S2, Table S3, Result S1): .../file_3717301/content .

Discussion, p. 7: the slow 3+1 dialect's identity codas were found in 15 of the 42 eastern repertoires, the fast 3++1 dialect's identity codas in 2 of the 26 western ones, and this asymmetry "supports a directionality" in the evolution of the dialects (slow = ancestral, fast = newer). The paper also says the same direction "mirrors" the historical spread of sperm whales into the sea from the Strait of Gibraltar and is "in agreement with" known movements of males; those statements are not tested here. A repertoire is all codas of one group on one day; only repertoires with at least 25 codas ("well sampled") are counted.

What the paper does not do, as far as a full read and a word search (p, permutation, random, null, test) show:

- **No test of the asymmetry and no unit of independence.** The 42 eastern repertoires come from 15 named social units recorded in seven summer seasons. Four eastern repertoires cluster with the slow dialect, from the units Zakpylos, Zante, Zak and Lakon. Three of those four units have shared history by the paper's account: "the Zak social unit split between summer 2005 and 2006, with some individuals joining the new Zante social unit and others joining up with whales from the old Pylos social unit to form a new social unit aptly named Zakpylos". The paper adds: "These are one-off observations and difficult to generalize but could hint at social association linking some of the occurrences of outlying dialect use".
- Western social units are unknown, so western repertoires are single group-days over 12 different years. The two regions were sampled in different ways. All eastern repertoires are from July and August; 7 of the 26 western ones are from May, June or September.
- One of the three western identity types (type 43, a 3+1 of about 0.60 s) lies between the slow form (type 41, 0.96 s) and a non-identity 3+1 of 0.46 s (type 46). A coda of intermediate tempo can fall on either side of that border.
- The paper's own Table S3 shows that with a stricter setting (critfact 35 to 55) only type 41 remains an identity coda in the west and only the eight-click type 82 in the east.
- Annotation differs by region (several observers and programs in the west, one observer and one program in the east). This cannot be checked with the released table.

## 3. Closest results here

Checked on `origin/main` at 4ba6d7d26: all 69 pages that use S782M or S28M, and word searches for the two counts, for ancestry and direction, for borrowing, identity codas, lineage, the unit names and the type numbers. Open pull requests were checked by title only (to #2106 by the duplicate check; #2107 to #2120 were read by title on 23 December at about 12:35 UTC, and none names the Mediterranean, dialects, identity codas or this paper).

Nobody here has tested or recounted the 15 of 42 against 2 of 26, counted one dialect's types in the other region's repertoires, or asked which unit belongs to which dialect. Every program that touches `dialectname` takes it as given. The nearest pages:

- **T-1709** (`theories/current/accent.md`): eastern units as the unit of analysis, by exchanging unit names, but for click speed and with fast-dialect codas only. Slow codas are removed before the test, so it cannot see a foreign type. Line 24 says the 2026 paper was not read.
- **T-862** and **T-856** (`theories/failed/nearby-units.md`, `hellenic-substitute.md`): how well one eastern unit's sample covers another unit's types. No split of types by dialect; T-862 lists dialect as unresolved.
- **T-845** (`theories/current/hellenic-budget.md`): type coverage over time inside a unit, units weighted equally in one check. It also carries the warning used in section 5: unit codes are "probable" and need not be separate sets of whales.
- **T-782** (`theories/current/typeexpiry.md`): prints one archive-wide count of codas by dialect and region and follows types from year to year inside a dialect. It counts codas, not repertoires or units.
- **T-1118** (`theories/current/coda-1118.md`): two leading types inside one dialect sharing recording files. Its line 79 names shared animals and repeated surveys as dependence, which is the point tested here.

Related in subject on other data: #1334 (foreign identity codas between Pacific clans, ours, open), #1730 (borrowing between Pacific clans), #1314 (repeated units counted as independent points in a published regression, ours, open). Open and not on main: #1985 names the Mediterranean; by title it is about call length at the start of an exchange.

Not checked: branches of open pull requests; a contributor's fork with an earlier Mediterranean screen (`experiments/interval-atlas/med`); pull request discussions. The title check is repeated before the plan is frozen and again before anything is sent.

## 4. Rival explanations

| Explanation | Linked-group test (primary) | Leaving out one group or season (check 1) | Faint cases only (check 2) | Strict labels (checks 3, 4) | Equal sampling (check 5) |
| --- | --- | --- | --- | --- | --- |
| A real asymmetry spread over eastern groups (the paper's reading needs this) | clear difference | survives every single removal | still there | still there | still there |
| A few linked units, recorded often, carry it | no clear difference although the group-day count looks strong | collapses when one named group goes | weak or gone | any | any |
| Label border: intermediate-tempo codas counted as western | any | any | carried by faint cases | shrinks or goes without type 43 or with confident labels only | any |
| Opportunity: larger repertoires show rare types more often; other months | any | any | any | any | changes when every repertoire is cut to 25 codas or to July and August |
| Context (slow codas when diving, fast at the surface; Frantzis & Alexiadou 2008 as cited in the paper) or annotator | not separable with this table | | | | |

The last row is why no outcome of this study can say anything about ancestry. It can only say whether the count that the ancestry reading partly rests on is distinguishable from chance when a group counts once.

## 5. Data

Source IDs in the project ledger: S782M (tables with types and dialects) and S28M (raw codas). OSF doi:10.17605/OSF.IO/W39RM. Licence: CC BY-SA 4.0 (`SOURCES.md:3851` for S28M, `:6118` for S782M). Credit goes to the Balearic and Hellenic survey teams for the recordings and to the authors for the catalogue and the model-based labels. No rows or coordinates are redistributed; the page reports counts only. Checksums below agree with `SOURCES.md:6119-6120` and `:3853`.

Warnings the project already attaches to these tables, kept on the page: eastern unit codes are "probable" and "need not identify separate sets of whales" (`theories/current/hellenic-budget.md:18-19`); western codas have no unit labels; the dialect and type labels are model-based and were fitted on the whole archive; the tables have been used by many earlier pages here, though not for this count.

| File | Bytes | Rows | SHA-256 |
| --- | ---: | ---: | --- |
| `data_MedSpermWhales_AnalysedCodas.csv` | 909,815 | 5,291 | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| `data_MedSpermWhales_RawCodas.csv` | 667,247 | 5,291 | `6e8ddf2e64ec3082e7075de11d49690a6c6d62af62cdb3d1e6dac6ecd94437b7` |

Only the first file is needed. Both hold the same 5,291 codas (checked by `codanum`; row order differs, so nothing may be joined by row position). Both programs verify the SHA-256 before reading.

Columns used: `grpvar` (repertoire), `loc` (`BAL` west, `HEL` east), `year`, `month`, `day`, `socunit`, `codatype`, and for checks `codacontam`, `codamax`, `dialectname`.

**Who is in.** Rule: every `grpvar` with at least 25 rows, all rows counted. The list comes from the data by code: 26 `BAL` and 42 `HEL` repertoires, 68 in all (agrees with the paper). No repertoire that meets the rule is left out of the primary test.

**Groups that count once (clusters).** All lists are built by code from these rules and must match the stated counts, or the run stops.

*East (linked units).* Split each `socunit` string into unit names at capital letters; drop `UNK`. The 15 names are Antikythira, Bestend, Casper, Chromo, Falasa, Ippolyti, Keri, Kythira, Lakon, Palaio, Pylos, Veneti, Zak, Zakpylos, Zante (`Zakpylos` is one name; the 17 strings also include `KeriUNK`, `PylosUNK`, `PylosVeneti`). Link two names if (a) they occur in one string, or (b) both are in {Zak, Zante, Zakpylos, Pylos}, the units whose whales the paper says moved between them. Clusters are the connected components. Expected: **11 clusters**, sizes 14, 6, 6, 3, 3, 3, 2, 2, 1, 1, 1 (the 14 is Pylos+Veneti+Zak+Zakpylos+Zante, with Veneti joined only through one shared recording; then Chromo 6, Keri 6, Bestend 3, Casper 3, Kythira 3, Lakon 2, Palaio 2, Antikythira 1, Falasa 1, Ippolyti 1).

**Rule (b) is not blind to the outcome.** The paper reports shared history only for units with outlying days, so the rule merges units of which two (Zak and Zante) are known to hold a positive repertoire, while the slow-clustered Zakpylos repertoire is a known zero; nothing comparable is known for the other units. Merging them is right on the facts (they are in part the same whales) but it usually makes "holds" harder to reach. For that reason the result under rule (a) alone (14 eastern clusters, sizes 6, 6, 6, 3, 3, 3, 3, 3, 2, 2, 2, 1, 1, 1) stands beside the primary result in the summary of the page, not only in a table. If the two fall in different outcome classes, the headline says that the answer depends on whether the units with documented shared history are merged.

*West (cruises).* The paper says codas were collected on research cruises of one to four weeks. Sort the 26 well-sampled `BAL` repertoires by first date; start a new cluster when the first date of a repertoire is more than 30 days after the last date of the previous one. Expected: **14 clusters**, sizes in date order 3, 3, 1, 1, 1, 2, 2, 2, 2, 2, 3, 1, 2, 1. This is a stand-in: whether two western days hold the same whales is not known. Check 7 shows the result under three other western rules.

Dated notes, settled before scoring (23 December 2026):
- `grpvar` 52 (`BAL`) covers two dates, 8 and 9 June 2021. It stays one repertoire, as released.
- `grpvar` 3 and 70 (`BAL`) hold recording positions 193 km and 113 km apart on one date. They stay as released; "one group" is doubtful there and the page says so.
- Three eastern dates hold two repertoires of different units. They stay separate, as released.

Dates already used: this is a recount of a published table, not a forecast on unseen encounters. Every number in it has been published or can be derived from the released file. It can move no check of the progress bar.

## 6. Primary test

One primary test. Every constant is written here.

1. **Foreign presence** of a repertoire r: for `HEL`, y_r = 1 if at least one of its rows has `codatype` in {33, 41, 43}, else 0. For `BAL`, y_r = 1 if at least one row has `codatype` in {47, 49, 82}, else 0. These are the identity types of the paper's main analysis (Table S3, critfact 15, minrep 15). All rows of the repertoire count, whatever `codacontam` and `codamax`.
2. **Cluster share**: s_c = (sum of y_r over the repertoires of cluster c) / (number of well-sampled repertoires in c).
3. **Statistic**: D = (mean of s_c over the 11 eastern clusters) − (mean of s_c over the 14 western clusters). Every cluster has weight one.
4. **Null**: the region label is unrelated to the clusters' shares. **Exact permutation test**: over all C(25, 11) = 4,457,400 ways of calling 11 of the 25 clusters "east", compute D* the same way. Two-sided p = (number of assignments with |D*| ≥ |D| − 1e-9) / 4,457,400. Ties count towards p. No random draws are involved. The first program gets the count by dynamic programming in whole numbers (every share is a multiple of 1/42; the comparison is done in integers); the second by listing all assignments.
5. **Interval, descriptive only**: 20,000 bootstrap draws with `numpy.random.default_rng(20261223)`. Clusters are ordered inside each region by their smallest `grpvar`. Each draw takes `rng.integers(0, 11, size=11)` for the east, then `rng.integers(0, 14, size=14)` for the west, and computes D from the drawn clusters. The interval runs from the 501st smallest to the 19,500th smallest of the 20,000 values, no interpolation. Control D found that such an interval contains the true value in about 91% of made-up data sets, not 95%, so the page calls it rough.

**Rule for the outcome** (the gap between .02 and .10 is the room between them):

- **Holds**: p ≤ .02 and D > 0.
- **Not established**: p ≥ .10.
- **Borderline**: .02 < p < .10.
- **Reversed**: p ≤ .02 and D < 0. It cannot happen if the released table reproduces the published counts and the two facts of section 14 that the Zakpylos slow-clustered repertoire holds no slow identity coda and that a Lakon repertoire holds many (D is then at least +0.002; from the two counts alone it could be as low as −0.037). The label exists so that the rule is complete.

Fixed in advance about wording:
- Under "not established" the page says that an asymmetry as large as the upper end of the interval cannot be excluded. "Not established" never means "symmetric".
- Under "holds", if any single removal in check 1 gives p ≥ .10, the summary says the result depends on that group or season and names it.
- The page says in the summary that this design reached "holds" in about a third to a half of made-up data sets with an effect of the published size: 53%, 43% and 33% when the within-group correlation is 0.05, 0.30 and 0.60 (control B).

Entry gate before the test (step 4 in section 10): from the released table, the number of well-sampled repertoires with y_r = 1 is compared with the published 15 of 42 (`HEL`) and 2 of 26 (`BAL`). If either differs by more than 2, stop and return to the architect. If it differs by 1 or 2, go on with the table's own counts and name the difference on the page.

## 7. Planned checks (eight)

Each repeats steps 1 to 4 with one thing changed. Rules for all of them:

- If repertoires are removed, the remaining ones keep their primary cluster (the 30-day rule and the linking rule are not run again), a cluster with none left is dropped, the clusters of each region are counted again, and the permutation runs over the new design.
- Where y is 0 or 1, the exact p comes from dynamic programming over exact fractions. Where y is not 0 or 1, it comes from listing every assignment with the 1e-9 tolerance: all 4,457,400 for checks 5(a) and 6, and the 125,970 of the 8 + 12 clusters left in check 5(b). Check 5(c) has y of 0 or 1 on 11 + 11 clusters and uses the dynamic program.
- No check changes the outcome label of section 6.

| # | Change | Threat it answers |
| --- | --- | --- |
| 1 | Leave out each of the 25 clusters in turn; then each eastern calendar year in turn (7 seasons). Report the range of D and p and name the cluster and the season whose removal changes most. | One linked group or one season carries the result (a natural group, not a single day). |
| 2 | (a) Faint cases only: drop every `HEL` repertoire whose `dialectname` is `slow` and every `BAL` repertoire whose `dialectname` is `fast`. (b) Strong cases only: y_r = 1 only if the foreign identity codas are at least 25% of all rows of the repertoire. | The asymmetry is a handful of days on which an eastern group used mostly slow codas. |
| 3 | Confident labels: a coda counts towards y_r only if `codacontam` is `clean` and `codamax` ≥ 0.80. Repertoires with no such coda stay in, with y_r = 0. | Codas near the border between tempo classes. |
| 4 | Other identity sets, west / east: (a) {33, 41} / {47, 49, 82}, our own set, in no row of Table S3, made by leaving out the intermediate type 43; (b) {41} / {82}, critfact 35 to 55; (c) {33, 41, 43} / {47, 82}, critfact 20 and 25; (d) {42, 43, 46} / {32, 44, 47, 49, 54, 62, 71, 82}, critfact 5. | The intermediate type 43 and the choice of the identity threshold. |
| 5 | Equal sampling. (a) Replace y_r by q_r, the chance that 25 rows drawn without replacement from the repertoire include at least one foreign identity coda (hypergeometric, exact). (b) The same at 50 rows, using only repertoires with at least 50 rows (18 `BAL`, 22 `HEL`). (c) Only repertoires recorded in July or August (all 42 `HEL`, 19 of 26 `BAL`). | Larger repertoires show rare types more often; the regions were recorded in partly different months. |
| 6 | Share instead of presence: y_r replaced by the foreign identity codas as a share of all rows of the repertoire. | Presence or absence is a crude measure. |
| 7 | Other clusters, one side changed at a time, the other side as in the primary test. East: rule (a) alone (14 clusters; this one also goes into the summary, see section 5); calendar year (7). West: calendar year (12 clusters); chains with gaps of 7 days or less (20); every repertoire alone (26). Last, every one of the 68 repertoires alone in both regions, by the hypergeometric distribution: this is the count the paper implies, and its answer is already known (section 14). | The western stand-in rule, rule (b), and how much grouping changes at all. |
| 8 | Repertoire-weighted statistic: D_w = (positive repertoires / all repertoires) in the east − the same in the west, with the cluster permutation of the primary design. In every assignment the two denominators are the repertoire totals of the clusters then called east and west. | Weighting every group equally hides or creates the effect. On made-up data this statistic had more false alarms in one world (3.35%) and less power than the primary one when groups differ, which is why it is a check and not the test. |

Not checkable here and said so on the page: annotator and software by region; dive phase and behaviour; whether western days share whales; whether eastern units other than the four named ones share whales.

## 8. Controls on made-up data, before the score

Made-up presence data on the real cluster sizes (east 14, 6, 6, 3, 3, 3, 2, 2, 1, 1, 1; west 3, 3, 1, 1, 1, 2, 2, 2, 2, 2, 3, 1, 2, 1). In controls A, B and D each cluster gets its own probability from a Beta distribution with mean m and within-cluster correlation rho (a = m(1−rho)/rho, b = (1−m)(1−rho)/rho); each repertoire is then present with that probability. 5,000 data sets per world; exact p by the dynamic program. Seeds: `numpy.random.default_rng(SeedSequence([20261224, world number, stream]))` with world numbers A01–A11 = 101–111, B01–B06 = 201–206, C01–C02 = 301–302, D01–D02 = 401–402, and stream 0 for data, 1 for bootstrap draws. Pass marks apply to the observed share.

- **Control A, false alarms.** Same m in both regions: m in {0.10, 0.25, 0.40}, rho in {0.05, 0.30, 0.60}, and two uneven worlds at m = 0.25 (rho 0.60 east with 0.05 west, and the reverse). Passed if p ≤ .02 occurs in at most 3.0% of data sets in every world, and p < .10 in at most 11.5%.
- **Control B, the published effect.** m = 0.357 east and 0.077 west, and half the difference around the same mean (0.287 and 0.147), each with rho in {0.05, 0.30, 0.60}. The two published shares are shares of repertoires; here they are used as means per cluster, and the power figures hold for that reading. Reported, not passed or failed; the sentence it triggers is in section 6.
- **Control C, a few linked groups only.** Fixed probabilities, no Beta draw. C01: the 14-repertoire eastern cluster 0.60, every other cluster 0.02. C02 (added in draft 2, because C01 is almost impossible to fail: one positive cluster alone gives p = 0.44 at best): the 14-repertoire cluster 0.60, the first of the two 2-repertoire eastern clusters in the order listed above 0.50, every other cluster in both regions 0.077. Passed if "holds" occurs in at most 10% of data sets in each.
- **Control D, coverage.** In the two worlds of control B with rho = 0.30, the share of bootstrap intervals (2,000 draws each, 1,000 data sets, linear interpolation of percentiles, end points included) that contain m_east − m_west. Reported only. The real interval uses 20,000 draws and no interpolation; the difference is far smaller than the interval.

A failed control A or C stops the work before any real score. The architect is told and the plan is changed in the open, with the failed version kept.

**Results so far (run on draft 1, 23 December 2026; the primary test has not changed since).** Standard errors in brackets, in percentage points.

- A: passed. Worst world for p ≤ .02: 2.10% (0.20), at m 0.25 with rho 0.05 east and 0.60 west. Worst for p < .10: 9.56% (0.42).
- B: "holds" at the published effect in 52.6% (0.7), 42.6% (0.7) and 32.6% (0.7) of data sets for rho 0.05, 0.30 and 0.60; "not established" in 23.2%, 31.1% and 38.5%. At half the effect "holds" in 13.0%, 9.9% and 8.0%.
- C01: passed, 0.10% (0.04). C02 (run on draft 2): passed, "holds" in 3.50% (0.26), borderline 16.7%, not established 79.8%.
- D: coverage 91.3% (0.9) and 91.5% (0.9).
- The dynamic program and a full listing gave the same count on 36 of 36 made-up data sets, and on the 36 saved data sets nearest the two limits.

## 9. What the second, independent program recomputes

Written from this text alone by another agent, without the first program, its lists or its intermediate tables. Plain Python standard library (no pandas, no numpy).

- SHA-256 of the input, checked before reading.
- The list of 68 well-sampled repertoires, the 11 eastern and 14 western clusters with their members, each built from the rules above and compared with the expected sizes.
- y_r for all 68, the gate counts, s_c, D.
- The exact p by another method: listing all 4,457,400 assignments.
- Checks 1 (clusters only), 2(a), 4(b), 5(a), and from check 7 the rule (a) version and the all-alone version (its own hypergeometric sum).

The two programs must agree on every count exactly and on D and p to 1e-9. Any difference is resolved before the page is written, and the cause is named. The bootstrap interval is not recomputed by the second program.

## 10. Order of work and stop points

1. Verify SHA-256. Build repertoires and clusters. **Stop** if any expected count or size differs.
2. Controls A to D on made-up data. **Stop** if A or C fails. (Done: A, B, C01 and D on draft 1, C02 on draft 2.)
3. Repeat the title check of new pull requests. Commit the frozen plan (this text as `plan.md`) on a local branch, before any real score. Nothing is pushed.
4. Entry gate: counts of y_r against 15/42 and 2/26. **Stop** if off by more than 2.
5. Primary test.
6. Checks 1 to 8.
7. Second program, comparison.
8. Result page, records, independent pre-ship check, then the owner decides about sending.

Every step runs in well under two minutes on one core. At most two processes at a time.

## 11. What each outcome would mean, and what it would not

- **Holds.** The difference is there between groups as defined here, not only between group-days. It would still not show ancestry: a slow form used when diving and a fast form at the surface, recorded in different proportions in the two regions, would give the same count. It would not show that western whales cannot make the fast form.
- **Not established.** This test does not distinguish the published asymmetry from chance when a group counts once; it may have missed a real one, since it reached "holds" in only about a third to a half of made-up data sets with an effect of the published size. It would not show that the regions are alike, it would not touch the paper's other grounds for its reading, and it would not show the paper's dialect split is wrong: the split itself is not tested here.
- **Borderline.** Said as such, with the checks deciding nothing.

In no case does the result bear on what a coda means or on what one whale's coda predicts about another whale.

## 12. The three likeliest ways to be wrong

1. **The clusters are wrong.** In the west, units are unknown; the same unit may return in other years, or one cruise may meet several unrelated groups. In the east, rule (b) rests on history that was reported only for outlying units. Too much grouping makes "not established" more likely, too little makes "holds" more likely. Check 7 gives the range (12 to 26 western clusters, 7 to 14 eastern); the summary carries the rule (a) result beside the primary one.
2. **Too little power.** 11 against 14 clusters. Control B says in advance that an effect of the published size would reach "holds" in 33% to 53% of data sets. The wording fixed in sections 6 and 11 keeps "not established" from being read as "no asymmetry".
3. **Labels.** Presence turns on single codas, and type 43 sits between two tempo classes. Checks 3 and 4 show the result with confident labels and without type 43. If the outcome class differs between the primary test and check 4(a), the page says the result depends on where the type border lies, in the summary and not only in a table.

## 13. Runners-up

- **Even spacing of male slow clicks** (Videsen et al. 2026): the reference in the paper is uniform random gaps, not the whales' own gaps reshuffled. Lost because the authors' data are on request only and 21 fresh pull requests work on click rhythm.
- **Catalogue order is not call order** (Miller 2026, Zenodo 22292130) and which pages here relied on it. Lost for now: it is not known how many pages are affected or whether the data on disk suffice.
- **Next-day social unit prediction** (Mevorach et al. 2025): the model was picked by test accuracy and the quoted chance level is 1/2^16. Lost because it is not about sound.
- **Narwhals with a known response to ships** as a real positive control for listener tests. Lost on species and on 125 to 213 MB of downloads against a nearly used budget.
- **Unused columns of S23** (boat passes with and without sonar). Lost because four fresh pull requests on sonar exposure have not been read.

## 14. What was seen, and what could not be checked

Seen by the architect before fixing this plan:

- The paper's main text in full, including: 15 of 42 and 2 of 26; that four eastern repertoires (Zakpylos, Zante, Zak, Lakon) cluster with the slow dialect; that three of them use type 41 in 59.4%, 88.5% and 61.4% of codas; that the Zakpylos one holds no slow identity coda; that Zak, Zakpylos and Lakon used both dialects in one year; that the eight-click identity coda was never recorded in the west.
- From the literature scout's reading of Table S7: in the other 12 positive eastern repertoires the slow identity codas are 0.7% to 6.2% of the repertoire; the two western repertoires hold 5.9% and 1.5% fast identity codas. **Which units those 12 belong to was not read by the scout's summary or by the architect.**
- Tables S2 and S3 of the supplement (type centroids, identity sets by parameter).
- The structure report (`med/structure/structure_report.md`): repertoire sizes, unit strings, cluster sizes under several rules, dates and positions of western repertoires, pooled counts per coda type and pooled quartiles of `codamax`. Nothing in it splits coda types by region, repertoire, unit or year. It does give 4-click counts per repertoire, which differ by region as the paper reports.

**What already follows from published numbers**, worked out by the critic or the architect on 23 December 2026 without opening the data:

- If the gate reproduces exactly, then with the two facts named in section 6, at least two eastern clusters (the Zak group and Lakon) have a share above zero, and D lies between +0.002 and +0.602. p can still fall anywhere from 0.000005 to 1: the outcome depends on which units hold the 12 faint cases, and "holds" needs at least five eastern clusters with a positive share.
- Check 7, every repertoire alone: two-sided p = 0.0193. So even with all 68 group-days counted as independent, the published count sits just under our .02 limit. The .02 and .10 limits were written in draft 1 before this number was computed by anyone here.
- Check 2(b), strong cases: one repertoire each of Zak, Zante and Lakon, none in the west, so D = 0.058 and p = 0.183. This also rests on the scout's Table S7 figures for the western repertoires.
- Check 4(b): all western values are 0.
- Check 8: D_w = 0.280; its p is not known.

Decisions made with the above in view and before any cluster share was computed: the limits .02 and .10; cluster-level means as the statistic; the 30-day cruise rule, chosen among four rules whose cluster counts (12, 20, 19, 14) were seen but not their outcomes; rule (b), see section 5.

Not computed or seen by anyone on our side: y_r by repertoire, any cluster share from the data, D, the primary p, or any check other than those listed just above.

Could not check:

- Table S7 itself was not read by the architect or the critic, to stay blind to which units hold the faint cases. So the 0.7–6.2%, 5.9% and 1.5% figures rest on the scout's reading.
- Whether the paper counted presence from the crisp type of each coda (as here) or from the fuzzy type probabilities. The entry gate will show.
- The journal page (the open copy at pure.mpg.de was read). Whether a correction or reply exists.
- Open pull requests were checked by title only.
- Annotator and software per repertoire are not in the released table.

## Changes from draft 1

After the independent critique (11 "must" findings, all taken) and the controls run:

- "Lineage" and "family" replaced by "linked units" or "groups"; the claim about the three units now quotes the paper ("shared history") and no longer calls all three "strongest cases".
- Rule (b) is declared outcome-linked; the rule (a) result moves into the summary with a fixed sentence for the case that the two disagree.
- Section 1 no longer says the east "mostly" uses the fast pattern (types 47 and 49 are at most 37% of eastern codas); "days" became "group-days"; the three-click and eight-click identity types are named.
- The "ten points" sentence is dropped: with these cluster counts the interval could never be narrow enough to trigger it.
- A rule for a fragile "holds" was added (check 1), and "reversed" is listed as its own label.
- Section 11 no longer says a null result means the count "cannot carry" the claim; it says the test may have missed a real effect.
- Check 8 states how denominators move under permutation; check 7 states that sides are changed one at a time and how each p is computed; checks 1, 2, 3, 5, 6 state what happens to emptied clusters, to repertoires without confident codas, and which rows form the denominator.
- Check 4(a) is labelled as our own set; "critfact 35 and above" became "35 to 55"; a July–August check was added as 5(c).
- Control C gained a second world that can fail; control B names rho for both effect sizes; seeds, percentile rule and the reading of the published shares as cluster means are written down.
- Section 14 lists what already follows from published numbers, including the all-alone p of 0.0193.

Draft 3, after the critic's second pass (four more findings, all taken): the computing rule for checks 5(b) and 5(c); the power statement gives the range instead of "fewer than half"; rule (b) no longer says all merged repertoires are known positives; two statements about the paper were brought back to its own words.
