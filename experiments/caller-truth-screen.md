# Caller ground-truth screen (Stage 1 Hear, `settled`)

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Plan:
[caller-truth-screen-plan.md](caller-truth-screen-plan.md), committed before
this page. Date of all checks: 22 December 2026; changes after the second
review and after the maintainer's review: 23 December 2026.

**Verdict: no usable open collection found.**

- The 11 candidates are four data releases, three catalogue searches, one
  GitHub organization, two studies with no data release and a group of
  earlier leads. 10 were decided and none passes U1–U5. The Harvard
  Dataverse search (candidate 6) could not be completed: HTTP 504 on the
  first run, then 403 on two later runs. *(Replaced: "HTTP 504 twice"; the
  saved responses show one 504.)*
- Among the candidates checked, no open sperm-whale coda collection fixes the
  caller of each coda by something other than the coda's own clicks.
- The same holds for repository work screened after the second review
  (array direction-of-arrival tracks, two-tag and stereo-tag labels, see
  [below](#post-hoc-after-the-second-review)): every label there is computed
  from the clicks themselves, and none is tied to a tracked or seen whale.
- Stage 1 `settled` cannot be tested on these public data. The progress bar
  does not move.

One new, verified fact came out of the screen. The Gero, Whitehead & Rendell
(2016) identity-cue workbook can be downloaded openly from its Zenodo mirror.
Every one of its 4,116 rows is a row of S01 `DominicaCodas.csv`: it is S01's
2005–2010 rows minus 272 rows of 2008. Where both files name a whale, they
agree on all 1,555 codas. The only labels it adds are 146 codas with the
two-whale label `6070/6068`, which S01 leaves unnamed. All labels rest on the
same IPI-based method. *(Corrected post hoc after the second review. Replaced:
"195 of its 1,701 labels are not in S01"; that count came from a matching
error, below. The first version said the labels "are already in S01".)*

The workbook also matches the paper's own counts: 4,116 codas, 3,876 typed
codas in 21 types, 65.0% for 1+1+3 and 5R1 and five recording years (Results,
section 3) and the type, unit, day and year totals of Figure 1. Its labelled codas
equal the paper's per-individual figures (1,602 typed codas, 18 whales with
two calves under one label), not the 1,502 codas given in the Results text,
which we could not reproduce ([below](#post-hoc-after-the-maintainers-review)).
*(Added after the maintainer's review, 23 December 2026.)*

## Criteria (from the plan)

| | Criterion |
| --- | --- |
| U1 | Physeter codas with a per-coda caller label |
| U2 | The label is independent of the coda's clicks (array fix matched to tracked or seen whales, simultaneous tags with a direct-path test, or drone/video). IPI matching, single-tag focal labels and photo-ID of who was present do not count. |
| U3 | Openly downloadable, no login, guestbook, token or request |
| U4 | At least 2 encounter dates; overlap with S01, S19A, S04, S05 and S06 stated |
| U5 | Needed files under 5 GB |

## Results per candidate

| # | Candidate | U1 | U2 | U3 | Decides |
| --- | --- | --- | --- | --- | --- |
| 1 | Dryad ck4h0 / Zenodo 4963528, Gero et al. identity cues | yes: 1,701 of 4,116 rows have `WhaleID` (17 labels, not 17 whales, below) | **no**: "photo-identification and acoustic size measurement" (IPI) | Dryad: API 401 "must have current bearer token", web 403. **Zenodo mirror: open**, CC0, same MD5 | U2. The Dryad original also fails U3; the Zenodo mirror passes it. All 4,116 rows are S01 rows (below; replaced: 4,056). |
| 2 | Mendeley msvscjgtfp v2, Jacobs et al. 2024 | no | no | yes | Root holds 57 files: 30 deployment-1 array WAVs (13 April 2018) and 27 prh tag files (2014–2016). Deployments 2–5 are not in the release ("available upon request"). No tag shares the array date, and nothing carries caller labels. [T-750](../theories/current/array-identity.md) ([#750](https://github.com/DenisSergeevitch/whales2human/pull/750)) reached the same answer first ("not with this release"); the first version did not cite it. |
| 3 | S64D Dataverse SWIHAN (birth drone) | no (the coda tables with absolute times are internal, per S64C) | possible (drone) | no (guestbook) | Already recorded. Nothing new. |
| 4 | Hugging Face `orrp/DSWP` (WhAM) | no | no | yes | 1,501 WAVs plus README and .gitattributes. No label file. Same material as S07. |
| 5 | Zenodo search (42 hits, both pages read) | — | — | — | Screened by title and licence; two records opened. Of those, only 4963528 (= #1) holds caller-labelled codas. 25462167 (Tatsis 2026, "acoustic receiver data") is **simulated** pressure traces. The rest are articles, unit- or clan-level data, or non-Physeter. |
| 6 | Harvard Dataverse search | — | — | — | HTTP 504 on the first run, then 403 "Access Denied" on two later runs (replaced: "504 on two tries"). **Not decided** (claim limit). |
| 7 | Dryad search "sperm whale coda" | — | — | — | 3 hits: ck4h0 (#1), 53g73 (Atlantic clans, unit level), 8jj26 (Galápagos turnover, no caller). |
| 8 | Project CETI GitHub (26 repositories) | no | no | yes | Data repositories: avatars-data (click bearings and surfacings, already S987A, no codas), coda-vowel-phonology (single-tag focal labels, already recorded), sw-combinatoriality (S01), galapagos-spectral-properties and the mesoscale-movement and birth suites. Coda-detector and Click-separator are acoustic separation *tools*, not truth. |
| 9 | Oliveira et al. 2016, Azores DTags (802 codas, 5 tags) | yes | no (stereo-tag focal is single-tag acoustics) | no data statement found | U2, U3 |
| 10 | NOAA SEFSC Gordon Gunter 2025 Gulf survey (towed array, drones, a tagged whale) | unknown | possible | no (analysis pending, no release) | Request lead |
| 11 | S1346A (MAMBAT, NEMO), S1337A, #1425 SDCLDE15 | no | no | on request or no labels | Rechecked by citation only. Nothing new. |

## The identity-cue workbook (candidate 1) in detail

[gero2016_identity_load.py](gero2016_identity_load.py) verifies SHA-256
values, reproduces the published counts and matches each row to S01:

```sh
python3 -I experiments/gero2016_identity_load.py DATA_DIR
```

Output (loader as corrected post hoc after the second review, keys at 4
decimals):

```text
S24G/gero2016_identity_cues_ici.xlsx: OK
S01/DominicaCodas.csv: OK

rows 4116; coda names 22; excluding NOISE 21 types, 3876 codas
1+1+3 1512, 5R1 1007: 0.612 of all rows, 0.650 of typed codas
assigned (WhaleID != 0): 1701 codas, 17 labels; units 9; dates 78; years [2005, 2007, 2008, 2009, 2010]
  four-digit IDs 15; other labels: 59871 (4 codas), 6070/6068 (160 codas)

S01 rows in the workbook's years: most decimals in duration and ICIs 4
matched to S01: 4116/4116 rows (4 with >1 S01 candidate); largest difference in a matched row 4.4e-16 s; S01 dates 97
  different ID: 0
  same ID: 1555
  workbook assigned; S01 IDN 0: 146
  workbook unassigned; S01 IDN 0: 2331
  workbook unassigned; S01 IDN set: 84
workbook labels not in S01: 146 of 1701 (8.6%); by label: 6070/6068 146
rows per year, workbook / S01: 2005 420/420, 2007 40/40, 2008 778/1050, 2009 304/304, 2010 2574/2574
every workbook row has its own S01 row (multiset containment): yes
```

Replaced: the first version's output, with keys rounded to 3 decimals. Its
match counts are wrong (see [below](#post-hoc-after-the-second-review)):

```text
assigned to a whale (WhaleID != 0): 1701 codas, 17 whales; units 9; dates 78; years [2005, 2007, 2008, 2009, 2010]

matched to S01: 4056/4116 rows (4 with >1 S01 candidate); S01 dates 97
  different ID: 0
  same ID: 1506
  workbook assigned; S01 IDN 0: 143
  workbook unassigned; S01 IDN 0: 2323
  workbook unassigned; S01 IDN set: 84
```

- **Published counts reproduced.** The paper's Results (section 3, page 4)
  attribute 4,116 codas to nine units in five different years, exclude noise
  codas and type the remaining 3,876 into 21 types, of which 1+1+3 and 5R1
  make up 65.0%. The workbook has 4,116 rows and 9 `Unit` values in five
  years; without its 240 `NOISE` rows it has 3,876 codas in 21 named types,
  and 1,512 + 1,007 (the totals in Figure 1) = 0.650 of them. Over all 4,116
  rows including noise, the share is 0.612. *(Replaced (23 December 2026):
  this bullet compared with the abstract only.)*
- **Not independent of S01.** All 4,116 rows match an S01 DominicaCodas row
  on date, click count, duration and all nine ICIs, to within 4.4e-16 s
  (float rounding), and each has its own S01 row. The workbook holds every
  S01 row of 2005, 2007, 2009 and 2010 and 778 of the 1,050 of 2008. Where
  both files name a whale, they agree on all 1,555 codas; no match has two
  different IDs. The workbook names a whale for 146 codas that S01 leaves at
  `IDN` 0, all with the two-whale label `6070/6068`. S01 names one for 84
  that the workbook leaves unassigned. 2,331 are unnamed in both.
  *(Replaced: 4,056 of 4,116 matched, 1,506 same, 143 named only in the
  workbook, 2,323 unnamed in both, and "the 60 unmatched rows were not
  examined". Those counts came from keys rounded to 3 decimals.)*
- **17 labels, not 17 whales.** 15 are four-digit IDs. `6070/6068` (160
  codas) names two whales without saying which called; it is the column of
  two merged calves in the paper's Figure 3. `59871` (4 codas) is a
  five-digit label that S01 also uses (and once as `59871?`); by its coda
  count it is the calf Antigone in the paper's supplementary Figure S4.
  The paper counts 18 individuals and 1,502 codas; see
  [below](#post-hoc-after-the-maintainers-review). *(Replaced: "17
  whales". Replaced (23 December 2026): "neither file explains it" for
  `59871`.)*
- **Why it cannot settle Stage 1.** The labels rest on photo-ID of who was
  present plus "acoustic size measurement", i.e. the coda's own inter-pulse
  interval. A test of an IPI-based caller rule against these labels would
  be circular. That is exactly the rival `settled` has to exclude.

## Post hoc after review

An independent reviewer read the committed branch. The changes below follow
that review. *(After the second review the loader output above was replaced;
the first version's output is kept there, marked as replaced.)*

1. **Labels not in S01.** The loader now also prints the named codas among
   the 60 unmatched rows:

   ```text
   post hoc: unmatched rows with a WhaleID 52; workbook labels not in S01 195 of 1701
   ```

   So 143 + 52 = 195 workbook labels (11%) are absent from S01. They use the
   same photo-ID + IPI method, so U2 still fails.

   *Replaced after the second review:* the 60 rows were unmatched only
   because of the 3-decimal keys, and treating "row not matched" as "label
   absent from S01" was wrong. The correct counts are 0 unmatched rows and
   146 of 1,701 labels (8.6%) not in S01, all `6070/6068`.
2. **Comparison with the paper.** "21 coda types" and "nine units" match.
   *Replaced (23 December 2026, after the maintainer's review):* this item
   also said that the abstract's "six years" disagree with the workbook's
   five, that the 65% needs a `NOISE`-free denominator chosen after seeing
   0.612, and that 4,116 is not a published figure. All three were wrong.
   The paper's Results (section 3, page 4) give 4,116 codas in five
   different years, exclude noise and give 65.0% of the remaining 3,876
   ([below](#post-hoc-after-the-maintainers-review)).
3. **Rows 5 and 7 were screened by title, not opened.** Only Zenodo 4963528
   and 25462167 were opened. Unopened records include:
   - 5009858 and 5016564 (Dryad mirrors of Atlantic clan and Galápagos
     turnover data; Dryad 53g73 and 8jj26 are the same);
   - 24578502 (coda vowels);
   - 22292130 and 22293586 (audits of a public coda corpus).

   Their titles and dates suggest reanalyses of existing collections, not new
   field caller truth. That remains unverified.
4. **Row 2 evidence.**
   - The screen script now fetches the Mendeley v2 description. It reads:
     "The other four deployments used in the above publication are also
     available upon request, but not included here due to data storage
     limitations."
   - Subfolders were not enumerated. The root listing holds all 30 array
     WAVs and 27 prh files.
   - The 30 deployment-1 WAVs alone are about 5 GB, at the U5 limit.
5. **Row 8 evidence.** The script now lists the avatars-data tree (commit
   `b8b728e2`). It has 652 entries in folders `Feb24_Dominica_Data`,
   `data_from_experiment_Nov23`, `dswp_parsed_data` and `sensing_module`, and
   0 paths containing "coda". The other row-8 content notes, and rows 3, 9
   and 10, rest on existing SOURCES.md entries or published pages. The
   script does not reproduce them.
6. **Overlap (U4).** Only S01 overlap was computed. The workbook's years
   (2005–2010) do not overlap S19A, S04, S05 or S06 (2014–2023).
7. **Steps beyond the plan.** The plan did not propose downloading the S24G
   workbook, its S01 row matching (keys rounded to 3 decimals, corrected to
   4 after the second review) or the comparison with the abstract. All three
   are exploratory checks done after the plan commit.
8. **Related open PRs added.**
   - #1064 and #1030 localize sources on the S09 WhaleSonic buoys from the
     clicks themselves. Without tracked or seen animals that is not U2 truth,
     but S09 with visual records would be.
   - #1576 packages a frozen test for a data holder to run on unreleased
     data. That is a model for request 1 or 4 if the files cannot be shared.

## Post hoc after the second review

A second independent review (23 December 2026) found a matching error and
related repository work that the first version had not cited. The changes
below follow it. The verdict does not change.

1. **S01 matching corrected.** The first loader rounded the match keys to 3
   decimals. Both files carry 4 decimals in 2005–2010, and the workbook's
   `Length` has float noise (0.15849999999999997 where S01 has 0.1585), so
   rounding split 60 true pairs. The loader now rounds to 4 decimals, checks
   that S01 has no more than 4 decimals in those years, and prints the
   largest difference in a matched row (4.4e-16 s). All 4,116 rows match. The
   corrected counts are in the output above; the first version's counts stay
   there, marked as replaced. Every label the workbook adds is the two-whale
   label `6070/6068`, so it names no single whale that S01 leaves unnamed.
2. **Repository work screened.** Merged pages were read on `main`, open PRs
   from their PR text. No code from them was run.

   | Work | What it labels | U1 | U2 | U3 | Decides |
   | --- | --- | --- | --- | --- | --- |
   | [T-750](../theories/current/array-identity.md) ([#750](https://github.com/DenisSergeevitch/whales2human/pull/750)) | S06 v2 vertical array, deployment 1 (13 April 2018) | no | no: no tag overlaps the array; geometry not resolved | yes | Same answer as row 2, reached first. |
   | [T-749](../theories/current/two-tag-labels.md) ([#749](https://github.com/DenisSergeevitch/whales2human/pull/749)) | Arrival time on two tags, S04 sw140a/b (20 May 2018), the only public audio from two whales tagged at once: 290 s | `Focal` per tag | no: the clock zero is set by other whales, and the credited calls are too close in delay | yes | U2, U4 (one date) |
   | [T-748](../theories/current/caller-audio.md) ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)) | `Focal` labels checked against audio on four tags | yes | no: the labels behave as loudness labels | yes | U2. It asks for the kind of label this screen looks for. |
   | [T-914](../theories/current/stereo-caller-label.md) ([#914](https://github.com/DenisSergeevitch/whales2human/pull/914)) | Delay between one tag's two hydrophones, S07 stereo clips (sw061b, 2 March 2015) | no: two sources or one, not which whale | no: one tag | yes | U1, U2 |
   | [T-1435](../theories/current/adeon-click-attribution.md) ([#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435)) and [#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858), on 4-channel 3D direction-of-arrival tracks from [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) | Clicks on SADEON deep seafloor landers, grouped into tracks by direction and used as reference labels for single-hydrophone attribution | no: deep-foraging echolocation clicks, not codas (stated in T-1435) | no: the direction comes from the clicks themselves and no track is tied to a tracked or seen whale | yes | U1, U2. A loudness-free source label, but not caller truth as U2 defines it. #1858 was merged after this branch was cut. |
   | [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) (for issue 1062, merged 22 December) | 2,802 coda rows with time and direction from NOAA's 2017 towed arrays off Hawaii ([S08](../SOURCES.md#s08-hawaiian-array)) | no: direction, not caller | no: bearing from the coda's own clicks | yes | U1, U2. Its data card advises against use with many whales at once. |
   | [S09](../SOURCES.md#s09-whalesonic) WhaleSonic (Norway buoy arrays, 2023–2024) | No caller labels in the release; every source assignment in our uses of it is ours | no | possible only with tracked or seen whales, which the ledger does not record | yes | U1. #1064 and #1030 localize from the clicks (row 8 of the first post hoc list). |
   | [S19A](../SOURCES.md#s19a-retagged-deployment) tag pairs (119a/b, 078a/c, 090a/b, 091a/b, 133a/b) | `Focal` on each tag | yes | no: each flag is a single-tag label; there is no public audio from both tags for a direct-path test (T-749); timing ([#297](https://github.com/DenisSergeevitch/whales2human/pull/297)) and depth ([T-877](../theories/current/depth-credit.md)) could not confirm the credits | yes | U2 |
   | #1476 (open) | Audit of public multi-tag archives for a paired listener test: 0 of 19 groups pass | — | — | — | No simultaneous-tag audio with caller tests in its groups: Norway tags have 0 codas, CETI 2024 has no raw audio, S19A has the same five pairs. Not U2. |
   | #1575 (open) | Archive leads: Galápagos 2023 aerial survey (video references, no synchronized attributed audio obtained), 1991 Dominica transponder cuts (no list of which animal called), NOAA 2014 satellite tags | no | possible (drone), not shown | no | U1, U3. A request lead like rows 3 and 10. |

   A sibling study by the same owner compares caller rules across the two
   tags of S19A pairs. It will be opened as its own PR, and this screen does
   not judge it. The plan's last related-work bullet names it by a local
   working label and calls it internal consistency. That line is not a
   finding of this screen. The plan stays frozen, so the note is here.
3. **Claim corrected.** The first version said all public caller labels
   found come from the coda's own clicks and listed only `Focal` and IPI
   labels. The full list also has stereo-tag delay (T-914) and array
   direction of arrival (T-1435, #1858, #1539). These are computed from the
   clicks too. They separate sources without loudness, but none is tied to a
   tracked or seen whale.
4. **Title.** The PR title said "10 checked open coda collections". Rows 5
   and 7 are searches, rows 9 and 10 have no data release and row 2 has no
   codas. The title now names 11 candidate releases, searches and leads.
5. **Dataverse record.** The saved responses show HTTP 504 on the first run
   and 403 "Access Denied" on the review run and the first post hoc rerun.
   The second reviewer's own rerun also got 403. The earlier "504 twice" is
   replaced throughout.

## Post hoc after the maintainer's review

The maintainer's review of
[#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)
(23 December 2026) found that this page misstated the paper. We then read the
open-access article (doi:10.1098/rsos.150372, PMC copy, 12 pages) and its
supplement. A new post hoc script,
[gero2016_paper_check.py](gero2016_paper_check.py), types in the paper's
counts and compares them with the workbook
([saved output](gero2016-paper-check-output.txt)). Every count below comes
from that output. The verdict does not change.

1. **The workbook matches the paper's coda and unit counts.**
   - Results, section 3 (page 4): 4,116 codas attributed to nine units in
     five different years, noise excluded, the remaining 3,876 typed into 21
     types, 1+1+3 39.0% and 5R1 26.0%, together 65.0%. The workbook gives
     4,116 rows, 3,876 typed rows in 21 types, 0.390, 0.260 and 0.650, and
     five years (2005, 2007–2010).
   - Figure 1 (page 5): the workbook's typed codas equal all 21 type totals
     (1+1+3 1,512, 5R1 1,007). Each workbook unit equals one unit column on
     codas, recording days and years (9 of 9). The workbook's dates come to
     78 calendar days and 87 unit days, as in the figure.
   - Six years: the abstract, the introduction, the field methods (section
     2.1), sections 3.1 and 3.2 and the discussion describe a six-year study,
     2005–2010. The recordings come
     from five of those years, as the Results, Figure 1 and the workbook
     agree.
   - One small difference: the Results text gives 243 (5.9%) codas excluded
     as noise, but 4,116 − 3,876 = 240, the workbook's `NOISE` count.
2. **Caller labels: 1,502 codas from 18 individuals (paper) against 1,701
   rows with 17 labels (this page).** The Results say that in units F, J and
   U each coda could be assigned to its caller, giving 1,502 codas from 18
   individuals. This page reported 1,701 codas with 17 labels and did not
   mention the difference.
   - 1,701 counts the workbook rows with a `WhaleID`, 99 `NOISE` rows
     included. The typed ones are 1,602 codas, all in the units that pair
     with F, J and U.
   - The paper's per-individual figures (Figure 3, page 8, for F;
     supplementary Figures S4 and S5 for J and U) show 988, 371 and 243
     typed codas, 1,602 in all. Each of the 17 workbook labels equals the
     coda total of one figure column in its unit (17 of 17). The script
     pairs labels with columns by equal coda total and stops if the pairing
     is not one to one, so these totals agree by construction: the evidence
     is that such a pairing exists. The IDs that the supplement gives for
     three females (Tables S3–S5) agree with it. Per-individual days and
     years were not compared; read from Figures 3 and S5 they differ for 3
     of the 17 columns (Quasi, Canopener and Spoon).
   - 18 against 17: the Figure 3 column "calves merged" pairs with
     `6070/6068`. Section 3.2 says the codas of the two living calves in
     unit F were pooled, because codas are hard to assign to one calf when
     several are present. Counting those two calves apart gives 18. `59871`
     pairs with the calf Antigone in Figure S4 (3 typed codas).
   - 1,502 is not reproduced. It is 100 fewer than the sum of the paper's
     own figures. No single label, year, unit-year, label-year, coda type
     or click count holds exactly 100 typed labelled codas or 199 labelled
     rows. It may be a slip in the text; we leave it open.
3. **Unchanged.** The paper assigns a coda to a whale by matching its
   inter-pulse interval to that whale's known value, among whales seen
   present. Such labels are not caller truth independent of the clicks, so
   S24G fails U2 and the verdict stands. The S01 match, the other candidates
   and the progress bar are unchanged.

## Later: names from photographs, for clicks but not codas

*Added 24 December 2026 by @NikitaZhidkov.* [T-2547](../theories/failed/photo-names.md)
joins two open files by time. 62 recordings of *hunting clicks* get the name
of the whale whose tail was photographed as it dived. They hold no codas, so
the verdict above stands.

## Request drafts

U2 data exist only on request. Drafts for a human to send (recipient role
and exact data) are kept locally and are not committed. They ask for:

1. **Jacobs et al. 2024:** vertical-array deployments 2–5, plus any
   simultaneous tags or visual records.
2. **The Project CETI drone and acoustics team:** a coda list for the birth
   encounter with drone-based emitter or position labels.
3. **NOAA SEFSC:** the 2025 Gulf towed-array windows that overlap drone
   footage or the tagged whale.
4. **The Oliveira/Azores tag team:** whether any of the five 2016 tags were
   deployed at the same time on whales of one group.

## Claim limits

- This is a metadata screen of fixed candidates, not proof that no open copy
  exists anywhere.
- The Harvard Dataverse search failed (HTTP 504 once, then 403; replaced:
  "504 twice").
- Repository work (second post hoc list) was screened from its merged pages
  and PR texts. None of its code was run.
- The criteria were written after first looks at three candidates (stated in
  the plan).
- The Zenodo search used one query string. Different wording might find more.
  Its 42 hits were screened by title and licence. Only 4963528 and 25462167
  were opened. The 2026 titles that look like reanalyses of public codas
  were not opened.
- Caller attribution in S01 and the workbook was not audited row by row. We
  rely on the published method statement.
- The comparison with the paper uses counts typed in from its open-access
  text, figures and supplement. The 164 recordings cannot be checked (the
  workbook has no recording field). Individual columns were compared on coda
  totals only. The 1,502 codas in the Results text were not reproduced.

## Repeat

```sh
python3 -I experiments/caller_truth_screen.py DATA_DIR/caller-truth-screen
python3 -I experiments/gero2016_identity_load.py DATA_DIR
python3 -I experiments/gero2016_paper_check.py DATA_DIR   # post hoc, after the maintainer's review
```

`DATA_DIR` is a folder outside the repository.

The first command needs network access and prints HTTP status and listings.
Endpoint responses can change over time. The second needs the two inputs
listed in [inputs.sha256](inputs.sha256). The third needs only the workbook
and prints [this output](gero2016-paper-check-output.txt). The workbook comes from
`https://zenodo.org/records/4963528` (file of 353,910 bytes, MD5
`dfc4170c0a63da879c548472ceef8acc`).
