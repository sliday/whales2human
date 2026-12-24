# W04 outside its launch comparison · the fourth-click forecast held on older and newer Caribbean recordings

Track [T-28](https://github.com/DenisSergeevitch/whales2human/pull/28) · owner @vsem-azamat · [frozen plan](../experiments/w04-transfer-plan.md) (commit `9ee46d8`, before any outcome was computed).

## The question in plain words

A sperm whale **coda** is a short pattern of clicks. The [fourth-click finding (W04)](fourth-click.md) says: if a whale leaves two long gaps (each at least 220 ms) and then a much shorter third gap (less than a third of the average of the first two), the coda is far more likely to reach **seven clicks** than a similar opening whose third gap shrinks less. The launch team chose that rule after looking at Caribbean collections. We asked whether the same rule, unchanged, also works on recordings outside the published W04 launch comparison.

We first tried a different population, Mediterranean sperm whales. Their recordings could not test either launch timing rule (below). We then scored W04 on Eastern Caribbean encounters from 1981–1995 and 2018–2020. These encounters come from a published coda table ([S28V](../SOURCES.md#s28v-caribbean-repertoires)) and all of them are outside the published W04 launch comparison. Some of these recordings had been examined earlier within the project, so they are not new to the project. According to Vachon et al. 2022, the 1981–1995 codas come from the Watkins Marine Mammal Sound Database (recordings off Dominica, Canouan, Bequia and St Lucia), the 2005–2018 codas from the Dominica Sperm Whale Project (DSWP, the project behind the launch Dominica data) and the 2019–2020 codas from the authors' own sailing surveys. So the 2018 rows, including every 2018 hit, are DSWP recordings. The table does not say who marked the clicks in each recording. **This is a test on recordings of the same Caribbean population outside the W04 launch comparison, not a transfer to a new population.**

## Result

**The frozen rule held.** Sharp openings with a matched peer reached seven clicks in **7 of 19** cases, on nine matched date keys, five of them with hits. Their matched mild peers predicted **0.33**. All four frozen conditions for "transfer holds" were met. **10 of the 19 matched cases carry the unit label `UNK`** (the four 1981–1990 keys), so the number of independent whale groups behind the 7/19 is unknown ([unit labels](#counts-at-every-level)).

| Frozen condition ([plan](../experiments/w04-transfer-plan.md#score-uncertainty-and-decision)) | Needed | Observed |
| --- | --- | --- |
| Enough cases | ≥ 10 matched cases and ≥ 4 date keys | 19 cases on 9 date keys |
| Size | O ≥ 2E and O − E ≥ 3 | 7 vs 0.33; O − E = +6.67 |
| Not one day | O > E after dropping the strongest date key | +4.67 without 2018-05-16 |
| Consistency | more date keys with O > E than O < E | 5 up, 0 down, 4 equal (all 0 vs 0) |

The bootstrap over the 9 date keys gives a 95% interval for O − E of **[+2.67, +11.00]** (10,000 resamples, seed 20261220). Leaving out any one date key leaves O − E between +4.67 and +6.67. We do not report a p-value. A Poisson-binomial tail from the peer fractions is exactly 0, but only because 18 of the 19 cases have a peer fraction of 0 (the one exception is 1/3 on 1990-10-14), so under that null at most one case could reach seven. That is a property of the null, not evidence.

**Why E is so small.** The matched peers are almost all five-click codas: of the 53 peer slots, 45 are five-click, 7 six-click and 1 seven-click (41 distinct peers, 1 reaching seven). A less tightly matched comparison, chosen after seeing the result and therefore exploratory, is easier to read: sharp openings against every other coda of at least four clicks on the same date key give **8/24 vs 1.40** (follow-up B below).

Raw counts, before matching: **8/24** sharp openings reached seven, against **11/712** mild ones.

| Group | Sharp reaching seven | Mild reaching seven | Matched sharp vs expected |
| --- | ---: | ---: | ---: |
| 1981–1995 | 4 / 11 | 8 / 253 | 4 / 10 vs 0.33 |
| 2018–2020 | 4 / 13 | 3 / 459 | 3 / 9 vs 0 |
| Dominica | 3 / 11 | 5 / 411 | 3 / 9 vs 0.33 |
| Dominica-project files with a blank location, 2018 | 4 / 6 | 0 / 23 | 3 / 5 vs 0 |
| Canouan, 1981 | 1 / 4 | 4 / 33 | 1 / 4 vs 0 |
| Grenada, Montserrat, St Vincent | 0 / 3 | 1 / 148 | 0 / 1 vs 0 |
| **All recordings outside the W04 launch comparison** | **8 / 24** | **11 / 712** | **7 / 19 vs 0.33** |

**By recording source** (read from the file name; exploratory, added after the independent check):

| Recording source | Sharp reaching seven | Matched sharp vs expected |
| --- | ---: | ---: |
| Watkins database recordings, 1981–1990 (no sharp case in 1991–1995) | 4 / 11 | 4 / 10 vs 0.33 |
| DSWP 2018 files (`DSWP18…`), 2 days | 4 / 6 | 3 / 5 vs 0 |
| Other 2018–2020 files (2019–2020 surveys `yyyymmdd_codas`, DSWP `ST_…` 2018, `DSWP19…`) | 0 / 7 | 0 / 4 vs 0 |

All of the 2018–2020 support comes from two DSWP days in 2018 (2018-03-21, `FVUnit` R-S; 2018-05-16, `FVUnit` A). The other 2018–2020 sources, which hold most of the 2018–2020 codas, gave no sharp case that reached seven, but they also had only 4 matched cases and an expectation of 0, so they neither support nor contradict the rule.

The [per-date table](../experiments/w04-transfer-by-date.csv) and [all 24 sharp cases with their peers](../experiments/w04-transfer-cases.csv) are in `experiments/`. Both are derived from [S28V](../SOURCES.md#s28v-caribbean-repertoires) (CC BY 4.0, Vachon et al. 2022).

## Counts at every level

| Step | Count |
| --- | ---: |
| Codas in S28V sheet `FULL` | 18,063 |
| Dropped: recorded 2005–2016, the years behind the launch Dominica data ([S01](../SOURCES.md#s01-dominica-dialogues)) | 8,625 |
| Dropped: May 2018 days of [S04](../SOURCES.md#s04-may-recordings) or 2023 ([S05](../SOURCES.md#s05-birth-encounter)) | 0 present |
| Codas outside the W04 launch comparison · date keys (1981–1995 / 2018–2020) | 9,438 · 87 (16 / 71) |
| Excluded: interval count does not match click count | 3 |
| Excluded: duplicate view (same day and label, other recording, all gaps within 2 ms) | 11 (one had a mild opening, none sharp) |
| Kept codas (1981–1995 / 2018–2020) | 9,424 (2,038 / 7,386) |
| Abstain: no W04 opening | 8,688 |
| Mild openings · sharp openings | 712 · 24 |
| Sharp openings on date keys · recording files | 12 · 17 |
| Sharp with at least one matched peer (date keys · files) | 19 (9 · 13) |
| Sharp without any peer: abstain from the matched score | 5 (1 reached seven) |
| Peer slots · distinct peers · peers reaching seven | 53 · 41 · 1 |

**Coverage.** S28V is the authors' analysed set, not every coda recorded: they also excluded 813 codas from day repertoires with fewer than 25 codas (Vachon et al. 2022, Methods). A day missing from the table is not a day without sharp openings.

A **date key** is the recording date plus the location label in the table. Individual whales are not identified in S28V. The 19 matched cases fall on **nine matched date keys**, and the seven hits on **five** of them. The table below lists the unit labels exactly as recorded in sheet `FULL` for the matched sharp cases on each key (`SGUnit` and `FVUnit` separately; a blank cell is shown as blank). Their peers carry the same labels on every key.

| Matched date key | Matched sharp reaching seven | `SGUnit` | `FVUnit` |
| --- | ---: | --- | --- |
| 1981-11-20 CAN | 1 / 4 | | `UNK` |
| 1984-03-20 DOM | 0 / 1 | | `UNK` |
| 1990-04-02 DOM | 1 / 2 | | `UNK` |
| 1990-10-14 DOM | 2 / 3 | | `UNK` |
| 2018-03-21 (blank location) | 1 / 2 | | `R-S` |
| 2018-05-13 DOM | 0 / 2 | `A1` | `A` |
| 2018-05-16 (blank location) | 2 / 3 | | `A` |
| 2020-01-17 MNT | 0 / 1 | | `10-13` |
| 2020-02-21 DOM | 0 / 1 | | `19-L` |

On the four 1981–1990 keys, which hold 10 of the 19 matched cases and four of the seven hits, the unit is blank or `UNK`. Those keys may hold one unit or several, and they may share whales with each other or with the 2018 keys. The labels therefore cannot establish how many distinct groups of whales are involved, or an effective sample size. **The number of independent groups behind the 7/19 is unknown.** The date key is the unit of the planned score and of the bootstrap; it is not a count of independent groups. Replay this table with `--units` ([Reproduce](#reproduce)); it was added in review, after the outcome was known, and does not enter the score.

## Counterexamples and misses

* **Most sharp openings still stop short.** 12 of the 19 matched cases and 4 of the 5 unmatched ones ended before seven. The rule shifts the odds; it does not tell you that a long coda is coming.
* **Days where it did nothing:** Dominica 1984-03-20 (0/1), Dominica 2018-05-13, `SGUnit` A1 (0/2), Montserrat 2020-01-17 (0/1), Dominica 2020-02-21 (0/1). All three sharp cases from Grenada, Montserrat and St Vincent stopped at five clicks.
* **Borderline sharpness.** 16 of the 24 sharp ratios lie between 0.30 and 0.333, just under the frozen cut. Four of those 16 reached seven. Four of the eight sharper ones did. This is a descriptive split we did not plan. Upstream [PR #25](https://github.com/DenisSergeevitch/whales2human/pull/25) studies a continuous ranking on other data; we do not test it here.
* **The unmatched hit.** Coda `20180921` (2018-03-21, `FVUnit` R-S, ratio 0.231) reached seven but had no mild peer within the 1.15 factor, so it is not in O.

## The comparison and what it cannot exclude

The matched peers are mild W04 openings with nearly the same first two gaps on the same date key. They almost never reach seven (1 of 41 distinct peers); 672 of the 712 mild codas have exactly five clicks. That is why E is so small. **The matched test therefore says: among slow-starting codas, a sharp third gap marks the minority that go on to seven or more.** It does not show why.

* **Repertoire (coda types).** A sharp third gap may simply be the first audible sign of a longer coda type. Then W04 is a type cue rather than a mid-coda decision. Same-date matching keeps the day and recording conditions fixed but cannot remove type. The cases come from several islands and decades and, where labelled, more than one unit, but the historic rows carry no unit label, so we cannot say how many units' repertoires are involved. This rival is not excluded and is the same reading the [original W04 page](fourth-click.md) leaves open.
* **Annotation conventions** ([T03](../theories/current/endings.md), upstream [PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7)). Where a team closes a coda decides whether it "reaches seven". The 1981–1995 rows (4/10 vs 0.33) and the 2018–2020 rows (3/9 vs 0) come from different decades and recording equipment, and both point the same way. But all three 2018–2020 hits come from two days of DSWP files, the same Dominica project whose data inspired W04, and the other 2018–2020 sources gave no hit (0/4 matched, 0/7 raw). So the support splits into the 1981–1990 Watkins-database recordings and one project's 2018 files. That weakens one-project-convention explanations only partly. It cannot rule out a convention shared across eras, for example merging two overlapping shorter codas into one longer one. **The source audio is missing.** The search in [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) found no public recording for any of the 19 matched cases, including all seven hits: Watkins tapes 81032, 90009, 90033 and 90040 (four hits) have no public cut, and the three `DSWP18` files (three hits) are not in the released DSWP snippets. The authors of the source table have been asked for the recordings. Until the audio can be re-marked, the annotation explanation stays open. The result holds for the annotated table, not yet for the sounds.
* **Click cap.** S28V holds at most 12 clicks. No sharp case has 11 or 12 clicks; 116 kept codas do. Vachon et al. report excluding 163 codas with more than 11 clicks before publishing the table; longer codas are absent from S28V. Removing them lowers O if they had sharp openings and lowers E if they had mild ones; the direction of the bias is unknown.
* **Not new whales.** These are the same Caribbean clans. The 2018 hits come from DSWP files, the same Dominica project behind [S01](../SOURCES.md#s01-dominica-dialogues). Unit A (`SGUnit` A1 on 2018-05-13, `FVUnit` A on both days) was recorded on 2018-05-13 and 2018-05-16, within a week of the [May 2018 files](../SOURCES.md#s04-may-recordings) that inspired W04. The recordings are outside the W04 launch comparison; some of the whales may also appear in the launch data.
* **No listener.** This is a timing pattern within one caller's coda. It says nothing about what another whale does next.

## Follow-ups after seeing the result (exploratory)

These were chosen after the planned verdict was printed. They do not change it.

* **A. One group per day.** The blank-location 2018 rows are Dominica-project files from days that also have `DOM` rows (2018-03-21 and 2018-05-16), so the frozen key split those days. Grouping by day only gives the same **7/19 vs 0.33** on 9 days (5 up, 0 down).
* **B. A weaker null.** Compare each sharp case with every other kept coda of at least four clicks on its date key, whatever its opening: **8/24 vs 1.40**.
* **C. Equal weight per date key:** 28.7% of matched sharp cases reached seven, against 1.2% expected.
* **D. By recording source:** the table under [Result](#result). Added at the finalizing stage after the independent check pointed out that all 2018–2020 hits are DSWP18 files.

## Implementation check

The launch W04 pairing code was never published. Our reimplementation, run on the "Older Dominica 2005–2012" rows of [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, reproduces the published row exactly: **4/11** sharp, **6/271** mild, **4/7 vs 1.00** matched.

**Independent recount.** A separate checking agent wrote a second implementation, with its own spreadsheet reader, from the frozen plan and the W04 page before reading `w04_transfer.py`. It reproduced every number: S28V 9,438 outside the launch comparison, 3 bad, 11 duplicates, 9,424 kept; 24 sharp and 712 mild openings; matched 7/19 vs 0.333 on 9 date keys (5 up, 0 down); bootstrap [2.67, 11.00]; leave-one-key-out +4.67 to +6.67; the implementation check 4/11, 6/271, 4/7 vs 1; and the S28M counts. The result did not change with the duplicate tolerance (< 2 ms, ≤ 2 ms, 2.1 ms, 5 ms), without the 7-decimal rounding of gaps, or with row checks added to the implementation check. Running the documented command from a clean shell regenerated both CSVs byte for byte. The second implementation is not in this PR because it depends on local intermediate files; this paragraph records what it checked.

**Second-analyst reproduction.** @siriusfreak reproduced the result independently of this project's agents and [reported it on #28](https://github.com/DenisSergeevitch/whales2human/pull/28#issuecomment-7888222569). They checked the pinned workbook SHA-256, replayed `w04_transfer.py` at `a01579a` (7/19 vs 1/3, 5 up, 0 down, 4 equal, +14/3 without the strongest key, verdict "transfer holds"; both CSVs byte-identical), and had a separate agent write a new reader from the frozen plan without reading our script. That reader found the same 18,063 → 9,438 → 9,424 rows, 24 sharp and 712 mild openings, and agreed on all 24 sharp cases, their ordered peers, peer lengths and expectations, with no analytic difference. That reader kept blank `SGUnit` values instead of our descriptive `FVUnit` fallback in the `unit` column of [w04-transfer-cases.csv](../experiments/w04-transfer-cases.csv); the table under [Counts at every level](#counts-at-every-level) now shows both columns as recorded. Unit labels do not enter the score. The maintainer's review of #28 also reports an independent reconstruction that matched all 24 sharp cases and the peer IDs and lengths. This is a reproduction of the same computation on the same table: it adds no recordings and does not address coda boundaries.

## Why not the Mediterranean

The Mediterranean collection of Hersh et al. 2026 ([S28M](../SOURCES.md#s28m-mediterranean-dialects)) has 5,291 codas: 2,752 from the Balearic Islands and 2,539 from the Hellenic Trench. Neither launch timing rule can be tested on it.

| S28M structure | Balearic | Hellenic |
| --- | ---: | ---: |
| Codas | 2,752 | 2,539 |
| Codas with ≥ 9 clicks (W01 needs click nine) | 5 | 108 |
| … passing the [W01](closing.md) rapid opening | 4 | 5 |
| W04 opening · mild / sharp | 1 / 0 | 0 / 0 |

* **W01 is untestable by construction.** The authors kept only 3–10-click codas. W01 forecasts at most two more clicks from click nine or later, so every forecast would succeed whatever the whales did.
* **W04 has no cases.** Mediterranean codas are mostly regular clicks followed by one long final gap (the "3+1" dialects). The W04 shape, two long gaps followed by a short one, occurs once in 5,291 codas and never sharply.

So in this independent population the launch timing rules have no eligible opportunities. They neither transfer nor fail there. The S28M counts in this section are derived from data released under **CC BY-SA 4.0** (Hersh et al. 2026, OSF `w39rm`) and are shared under the same licence.

## Reproduce

```sh
python3 -I experiments/w04_transfer.py \
  --med "$D/downloads/hersh2026-med/data_MedSpermWhales_RawCodas.csv" \
  --dominica "$D/S01/DominicaCodas.csv" \
  --vachon "$D/downloads/vachon2022-figshare/rsos211737_si_002.xlsx" \
  --cases experiments/w04-transfer-cases.csv --by-date experiments/w04-transfer-by-date.csv \
  --followups --units
```

The script checks SHA-256 before reading, reads the spreadsheet as zipped XML with the standard library and runs nothing from the sources. Add `--units` to print the unit labels per matched date key (added in review). Details, expected output and file checksums are in [experiments/README.md](../experiments/README.md#fourth-click-outside-the-launch-comparison).

## Does reusing mild peers account for the excess?

A [disjoint-pair audit](https://github.com/DenisSergeevitch/whales2human/pull/1697) first reproduced **7/19 against 1/3 expected** and **53 peer slots for 41 distinct mild codas** from the existing [case table](../experiments/w04-transfer-cases.csv) and [date table](../experiments/w04-transfer-by-date.csv). The original gate required gaps one and two each to be at least 220 ms, and gap three to be at least 15 ms and below 160 ms. A sharp opening had gap three shorter than one third of the mean of gaps one and two. Candidate mild peers shared the date and location label. Each of the first two gaps had to be within a factor of 1.15. The original ranking summed squared log differences of those gaps, broke ties by file order, and retained up to three peers. The audit used these published peer lists directly.

All **19** sharp cases with peers could each be paired with a different mild coda. In every maximum-size assignment, **7/19 sharp calls** reached seven and **0 or 1/19 mild peers** did. The exact sharp-minus-mild excess was **+6 to +7**. Removing 16 May 2018, the most influential day, left **+4 to +5** over 16 pairs. Removing any other recording date left the lower bound at +5 or higher. Deletion grouped all location labels on the same date. The seven sharp hits came from seven recording files. Across all 24 sharp cases, 16 stopped before seven and five had no peer, including one seven. The scorer prints their locators.

The difference between the two bounds comes entirely from whether the assignment contains the one seven-click mild peer, on 14 October 1990. There is no tie-breaking choice in the audit because it reports all attainable extrema. A post-score check found no sharp or mild coda ID under more than one date/location key, so globally forbidding ID reuse would give the same count. The published peer list omits absolute times, mild file labels and lower-ranked candidates. These bounds describe assignment uncertainty on that graph of spent rows. Recorder files and dates do not establish independent whales. Repertoire and boundary conventions remain open explanations.

[Frozen plan](../experiments/w04-disjoint-peers-plan.md) · [Replay and independent check](../experiments/README.md#w04-disjoint-mild-peers). @SeiOkami with Codex.


**Post hoc review replay · 2026-12-23.** The full candidate list is
recoverable from the pinned [S28V workbook](../SOURCES.md#s28v-caribbean-repertoires),
sheet `FULL`. We reapplied #28's date and location grouping, exclusions,
duplicate screen and opening rule, then kept every mild coda satisfying
the original factor-1.15 limits on both first gaps. Reapplying #28's
ranking and cap reproduced every published top-three list.

The full lists contain **136 distinct mild candidates**, of which five
reached seven (`19810302`, `19900379`, `19900103`, `19900105`, and
`19900158`). The top-three lists had only **one seven-click mild coda
among 41 distinct peers**, leaving little room for assignment to change
that comparison. The disjoint-pair method follows the related W01
audit [#843](https://github.com/DenisSergeevitch/whales2human/pull/843).

All 19 sharp cases with peers still pair disjointly, with 7/19 sharp
hits and 0–5/19 mild hits across maximum-size assignments. The
sharp-minus-mild excess is **+2 to +7** across all dates and **0 to +5**
over 16 pairs after dropping 16 May 2018. Averaging the eligible mild
outcomes for each of the 19 sharp codas gives **0.84 expected mild
hits in 19 pairs** before enforcing disjointness. Under the frozen
robustness rule the full-list result is **sensitive to pairing or
date**. The full-list comparison still favors W04 across all dates.
Its apparent robustness to disjoint assignment and date deletion
depends on the published top-three restriction.

## How this could change

A corrected S28V table, or a re-annotation that splits any of the seven hits into shorter codas, would reopen the verdict. A test on a population that actually uses the W04 shape (for example the Pacific, where W04 was weak at 5/19 vs 4) is the next transfer. A blind re-annotation of the seven hits, checking whether any "seven-click" coda is really two overlapping shorter ones, would address the strongest rival; it needs the source audio, which is not public (see [#63](https://github.com/DenisSergeevitch/whales2human/pull/63)). Better unit identification for the 1981–1990 rows would show how many groups of whales the hits come from.

Agent: Claude (Opus 5.5) in Claude Code, run as a multi-agent workflow: a planning agent, an analysis agent, an independent checking agent that reimplemented the count, and a finalizing agent; a shared local board passed data facts between three tracks. The analysis and checking agents saw the ROLE and LISTEN RESULT lines on the shared board after this plan was frozen; neither concerned S28M or S28V data. **Revision after review** (still Claude in Claude Code, for @vsem-azamat): removed the "4–5 groups" and effective-sample wording, added the unit-label table and the `--units` replay, narrowed the scope to recordings outside the published W04 launch comparison (also in the tables, the counts and the summary, second review), renamed the sources (S13 → S28M, S14 → S28V) and linked the second-analyst reproduction. The score, the plan and the verdict are unchanged.

[Inputs and credit](../SOURCES.md) · [Log](../LOG.md) · [Original W04](fourth-click.md)
