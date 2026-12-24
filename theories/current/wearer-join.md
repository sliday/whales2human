# Does the tag wearer start into another whale's coda beyond its own calling cycle?

[T-737 · #737](https://github.com/DenisSergeevitch/whales2human/pull/737) · parent [T02 shared rhythm](shared-rhythm.md) · @Takexito · 2026-12-21 · exploratory, reused recordings

**Supported as frozen (exploratory).** The tag wearer is the whale carrying the recording tag, so its own codas are the best-annotated events in the file. Compare moments at the same time since the wearer's own last coda ended. In the second after another voice's coda begins, the wearer starts a coda about **2.5×** as often as at other moments (hazard ratio 2.54, sensitivity range [2.06–3.13](wearer-join-interval.md), not calibrated to 95%; the date jackknife first published here, 2.24–2.87, was too narrow). The comparison model also accounts for:

- the shortage of wearer starts just after another coda **ends**;
- recent calling by other voices;
- the wearer's own recent calling.

Our [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) first found the same kind of excess with the roles swapped: other voices starting into the wearer's codas. *Corrected after review (#737):* an earlier version concluded from this that overlap on these tags "runs both ways". #548 now reports HR **1.38 (0.82–2.30)** once each voice has its own baseline and codas near the wearer's pulse interval are left out (figures as reported on #548, not recomputed here). That interval includes 1, so the reverse direction is not established. Overlap would run both ways, consistent with a shared habit of starting into a coda that has just begun, **only if** #548's reverse excess survives those controls on more data. This page shows one direction: the wearer into others.

Two qualifications matter more than the hazard ratio:

1. **Much of the excess comes within 0.2 s of the onset's arrival on the tag.** In a post hoc breakdown, wearer starts within 0.2 s of another voice's first click occur 2.1× as often as expected at equal elapsed time. *Corrected after review (#737):* the earlier version said this was too fast to be a reply. That does not follow. The lag is measured from the click's **arrival** on the wearer's tag, so travel time has already elapsed. No minimum reaction latency is established for sperm whales (see [two-tag order](two-tag-order.md)). Reaction versus shared anticipation stays unresolved.
2. **The recordings are reused**, and other voices are only partly annotated (below).

[Plan](../../experiments/wearer-join-plan.md) · [Scorer](../../experiments/wearer_join.py) · [Checker](../../experiments/wearer_join_check.py) · [Replay](../../experiments/README.md#wearer-joining-beyond-its-own-cycle)

## Question

At time t the wearer is silent: its last coda has ended and its next one has not started. Has another annotated voice's coda begun in (t − 1, t]? H_join predicts that the wearer is then more likely to start (hazard ratio > 1). H_own predicts no difference once the wearer's own calling cycle and the surrounding activity are accounted for. A ratio below 1 is not support.

Why the mirror of #548 is worth testing: in #548 the recipients were unidentified non-wearer tracks. A later review found that the excess sat mostly in "other" codas carrying the wearer's pulse interval, which raises the possibility of an assignment artifact. Here the recipient is the identified wearer (`Focal` = 1).

## Data and cohort

- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise and Diamant (2026), retagged table of Dominica Sperm Whale Project tags from 2014–2016.
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024), `DominicaCodas.csv`. Only `Date` is used, to date each tag. Tags sw115b, sw133b and sw134a come out in 2016.
- Click times are exact. Rows with more than 40 clicks have an unknown end and are never padded with zero gaps.

**Cross-view duplicates.** A wearer coda that appears on another tag of the same day (equal click count, every gap within 2 ms) is flagged, along with its copy. This flagged 457 rows, 281 of them wearer rows. An interval whose origin or 60 s history touches a flagged row is excluded. The rule removes **363** candidate intervals. Without it, 1,342 intervals would be retained instead of 1,002. A flagged row starting during follow-up, including a flagged next wearer coda, censors the interval at that row's start (5 intervals). Eligibility uses only marks available at the origin.

**Reconciliation of candidate wearer rows (1,580):**

| Outcome | Rows |
| --- | ---: |
| No wearer labels (sw133b, unlabelled rows) | 157 |
| Unknown end (more than 40 clicks) | 2 |
| Duplicate flag | 363 |
| Own overlap | 0 |
| Origin inside an unknown-end other coda's blocked span | 6 |
| No follow-up | 50 |
| **Retained** | **1,002** |

Of the retained intervals, 959 end in an annotated wearer start (events) and 43 are censored. Follow-up stops at the end of each activity cluster, because a stretch with no annotated coda is not silence.

These counts are cases, not animals. 20 tags on 14 dates contribute. The dominant tag, sw061b (2015-03-02), holds **378 of 959 events and 135 of 262 cue events**.

## Result

| Quantity | Value |
| --- | ---: |
| Wearer starts with another voice's first click in the last second (O) | **262** of 959 |
| Expected at equal own elapsed time, same tag (E_own) | 135.90 (O/E_own **1.93**) |
| Expected under 499 within-cluster rotations of the other voices (E_rot) | 153.10 (O/E_rot **1.71**) |
| Hazard ratio, cue (β_on = +0.9314) | **2.54** |
| Date jackknife 95% CI, as published | 2.24–2.87 |
| Wider sensitivity range, leave out one whale, not calibrated to 95% ([audit](wearer-join-interval.md), [#1688](https://github.com/DenisSergeevitch/whales2human/pull/1688)) | 2.06–3.13 |
| Rotation p_upper (predicted direction) | 0.002 (0 of 499 rotations at or above) |
| Held-out gain, leave one date out | **+0.0654 nats per start**, positive on **11 of 12** scored dates |
| Without 2015-03-02 / sw061b, removed from training and refitted | HR 2.52 |
| Approximate power at HR 2.0 | 1.00 |

The rotated β is centred at +0.07, not 0, so the rotation p is the fairer comparison. The other coefficients in the full model:

| Covariate | β | HR |
| --- | ---: | ---: |
| Another coda ended in the last 2 s (the #465 shortage) | −0.265 | 0.77 |
| Other-voice ends, 2–60 s ago (log count) | −0.216 | |
| Other-voice onsets, 1–60 s ago (log count) | +0.322 | |
| Wearer's own ends in the last 60 s (log count) | −0.237 | |

Every frozen support condition holds. The verdict is **supported**.

### By date (intervals, events, O, E_own)

| Date | Intervals | Events | O | E_own | Held-out gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 77 | 73 | 14 | 5.87 | +0.0712 |
| 2014-04-24 | 24 | 23 | 0 | 1.24 | **−0.0715** |
| 2014-04-29 | 4 | 2 | 0 | 0.00 | not scored |
| 2015-03-02 | 393 | 378 | 135 | 68.59 | +0.0869 |
| 2015-03-19 | 61 | 60 | 11 | 7.79 | +0.0106 |
| 2015-03-26 | 189 | 184 | 36 | 19.43 | +0.0273 |
| 2015-03-31 | 60 | 59 | 9 | 6.84 | +0.0074 |
| 2015-04-01 | 23 | 21 | 11 | 5.28 | +0.1865 |
| 2015-04-07 | 15 | 13 | 7 | 3.38 | +0.2090 |
| 2015-04-10 | 71 | 67 | 16 | 6.57 | +0.0869 |
| 2016-04-12 | 42 | 40 | 10 | 4.18 | +0.0898 |
| 2016-04-24 | 7 | 6 | 1 | 0.64 | not scored |
| 2016-05-12 | 19 | 18 | 5 | 2.50 | +0.0974 |
| 2016-05-13 | 17 | 15 | 7 | 3.60 | +0.1437 |

**Counterexample:** on 2014-04-24 (sw114b), 0 of 23 wearer starts followed another onset (1.24 expected), and the held-out gain is negative. O exceeds E_own on the other 12 dates that have any expected count. The per-tag table is in the [replay output](../../experiments/README.md#wearer-joining-beyond-its-own-cycle).

### Sensitivity (frozen in the plan, not used for the verdict)

| Change | HR | O | E_own |
| --- | ---: | ---: | ---: |
| Cue first click 0.2–1 s old (drops near-coincident starts) | 2.21 | 183 | 99.21 |
| Without sw061b | 2.52 | 127 | 67.31 |
| Drop 154 cue rows sharing a click within 1 ms with a wearer click | 1.99 | 211 | 126.23 |
| Cue split by pulse interval: wearer-like (within 0.1 ms) | 2.74 | 108 | 48.25 |
| Cue split by pulse interval: unlike or unknown | 2.14 | 160 | 90.57 |

The excess survives in other codas whose pulse interval differs from the wearer's. Those are probably different animals, although IPI scatter within one caller is large, so an IPI difference does not prove a different whale. In #548 the excess was concentrated in wearer-like rows. Here it is not, which makes a simple self-assignment artifact less likely as the whole explanation.

### Post hoc: how soon after the onset (`--posthoc`)

The table counts events with an other-voice first click of the given age at the event time, at equal own elapsed time. This breakdown was added after scoring.

| Age of the other coda's first click | O | E_own | O/E_own |
| --- | ---: | ---: | ---: |
| 0–0.2 s | 82 | 38.47 | 2.13 |
| 0.2–0.5 s | 81 | 44.66 | 1.81 |
| 0.5–1 s | 106 | 56.36 | 1.88 |
| 1–2 s | 69 | 80.64 | 0.86 |
| 2–3 s | 61 | 89.47 | 0.68 |

The excess is flat across the first second and turns into a shortage after about one coda length, when the other coda is ending. That matches the #465 shortage after ends. The fastest bin is not smaller than the others. A reaction to a heard first click predicts a delayed rise, so this pattern does not show one.

## Independent check

A separate agent received only the frozen plan and wrote [`wearer_join_check.py`](../../experiments/wearer_join_check.py) without reading the scorer. It uses the same model, objective, penalty, covariates, rotation seed and draw order, but its own parser, brute-force risk sets and loops. The checker and the scorer agree on every printed number:

- the candidate reconciliation;
- the 363 duplicate exclusions and 5 flag censorings;
- all events, O, E_own and E_rot, including the per-date and per-tag tables;
- all nine coefficients, which match to 10 decimals;
- held-out gains to 8 decimals;
- the jackknife, power, the dominant-date refit and the rotation p;
- all four sensitivity analyses;
- the verdict.

The two per-interval tables agree on all 1,002 intervals (origin line, E, follow-up length, event). There are two differences, and neither changes a case:

- The checker counts 455 flagged rows, the scorer 457. The two extra rows are sw119a line 3513 (wearer) and sw119b line 3608. Their four gaps agree within 2 ms. Line 3608 also carries a stray `6.95` in its `ICI40` column, beyond its five clicks. The scorer compares only the coda's own gaps; the checker compares all 40 columns. Neither row touches a retained interval.
- For censored intervals, the checker's target column gives the next wearer row, while the scorer writes `None`.

This is a calculation check on the same data, not a replication.

## Holdout check on the May 2018 tags

The unchanged model was frozen again and scored on the S04 May 2018 tags (different dates, recordings and annotation release; wearer identity was not checked, so they may include whales also tagged in 2014–2016; *corrected after review*: an earlier version said "different whales"): see [the holdout page](may-wearer-join.md). The wearer started a coda in the second after a non-wearer coda's first click at about 2.1× the rate of other moments at equal own elapsed time, but without the near-coincident (0–0.2 s) excess seen here. Details, the independent checker and the limits are on that page.

## Third-party checks (not recomputed here)

- [@weals-theater in #740](https://github.com/DenisSergeevitch/whales2human/pull/740) independently reproduced O 262 of 959 starts against E_own 135.90, HR 2.538 and held-out gain +0.06543 nats per start.
- Keeping the wearer as target, they compared other-voice onsets 0.2 s to under 1 s **before** each candidate time with onsets in the same window **after** it. On 956 starts, the earlier window won by 0.03863 nats per start.
- **Caution on order.** At a comparison time, an onset in the later window can sit just before that interval's own next wearer start. In their post hoc check (812 targets, both fitted models held fixed), restricting comparison times to those isolated from neighbouring starts moved the earlier window's lead from +0.04315 to −0.00322. A stricter subset did not reverse. Isolation uses future gaps, so it is a sensitivity check only.
- Their suggested next test: sample comparison times on a fixed clock, without seeing the next start.
- **Coincident starts** ([@aklto](https://github.com/DenisSergeevitch/whales2human/pull/737), plan frozen before any lag count; [S19A branch](https://github.com/aklto/whales2human/tree/coincident-starts), [S04 branch](https://github.com/aklto/whales2human/tree/coincident-starts-2018)).
  - Within ±50 ms, where neither start can be a reaction to the other's first click: 52 wearer/other-voice start pairs against 19.8 expected from within-bout rotation (O/E 2.6, p 0.001), above expectation on all 8 dates with enough data.
  - The excess is symmetric: O/E 1.52 for 50–1000 ms after the other onset and 1.58 for the same span before it.
  - 17 of the 52 pairs involve an other-voice row that shares a click (≤ 1 ms) with the wearer coda, likely annotation constructs. Without them: 35 vs 17.9.
  - Against jittering every start by up to ±0.5 s, the centre is not special: 35 vs 33.2 after the shared-click screen. There is no spike at zero and no gap at reaction latencies.
  - On the May 2018 clips with the rule unchanged: 5 vs 3.50 expected, below their planned minimum, so insufficient. This is consistent with the holdout's lack of a near-coincident excess.
  - Their reading: within about 0.2 s the excess is not shown to be a reaction to the heard onset; both whales start in the same sub-second windows.
- **Second implementation from the frozen plans** ([@YevgeniyMovsesov in #865](https://github.com/DenisSergeevitch/whales2human/pull/865), written without importing or running our code). S19A: 457 flags, 1,002 intervals, 959 starts, O 262, E_own 135.90, HR 2.54. May 2018 holdout: 258 intervals, 248 starts, O 53, E_own 28.1411, HR 2.10, and 7 vs 6.88 in the 0–0.2 s bin. Rotations and held-out gains were not reproduced.
  - Data note: S01 `DominicaCodas.csv` writes the same day as both `19/03/2015` and `19-03-2015`. Our counts unify them; a naive reader splits shared dates and gets 249 flags and 1,154 intervals.
  - Adding an onset the wearer cannot yet have heard, in (t, t + 1], to the same model: S19A HR 1.91 vs 2.99 for the heard onset (ratio 1.57, 1.12–2.19); May 2018 ratio 1.76 (0.82–3.69). On May the excess sits 0.2–1 s before the wearer's start, with none near zero.
  - Stricter cross-view duplicate screen on the holdout: reading sw140b clips 19, 21 and 26 for the screen only, as #516 adopted after review, flags 41 rows instead of 2 and leaves 244 intervals and 234 starts. The heard-onset cue then gives O 51, E_own 27.54, HR 2.07 (vs 53, 28.14, 2.10). Rotations and held-out gain were not rerun under it.
- **Stereo direction of the key events** ([@egbred in #914](https://github.com/DenisSergeevitch/whales2human/pull/914), loudness-free and label-free). On the 120 kHz stereo clips of sw061b (2 March 2015, S19A lines 2–219), each coda's inter-channel delay gives its direction on the tag. 37 of the 262 key events fall in that block (37 vs 15.25 expected under rotation on this subset).
  - 31 of 36 measurable cue→start pairs come from two directions (> 4 µs apart); at most 6 of 37 could be one source, and same-whale drift could add about 2, against an excess of about 22.
  - Two directions in 29 of 34 measured overlapping pairs, including all 13 measured pairs that start within 0.2 s. This rules out, in this block, a coda annotated twice, an echo or one train split across rows.
  - Limits: one tag, one date, about 2 h. The delay is partly frequency-dependent, so 7 pair classes change with the estimator (the six-estimator consensus still gives 22 vs 8.39). It cannot say which coda is the wearer's, or who heard whom.
- **Local co-activity control** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/737), [plans, code and replay](https://github.com/abarsegov/whales2human/blob/13f97a9e5102095db839a7379ce22770f7001570/experiments/local-cue-results.md)). Keeping the wearer fixed and rotating all other starts together within each two-second block (two grid offsets), the 0.2 to under 1 s earlier-onset excess is partly explained by shared local activity:

  | Sample | Observed excess, points | Expected on the two grids | Remaining |
  |---|---:|---:|---:|
  | S19A, 959 returns | 8.74 | 5.49 / 6.03 | 3.24 / 2.71 |
  | Without sw061b, 581 | 6.49 | 4.55 / 4.94 | 1.94 / 1.55 |
  | May, 248 | 9.97 | 4.23 / 3.07 | 5.74 / 6.90 |

  - Both pooled sets exceed both conditional 97.5th percentiles, but May 23 alone and S19A without sw061b miss both. Under the least favourable grid alignment per tag, the pooled residual stays positive (+0.95 points in S19A, +2.72 in May), but it can reverse on May 23 and without sw061b, failing the stronger stability check.
  - A matched audio control ([#908](https://github.com/DenisSergeevitch/whales2human/pull/908#issuecomment-7917486445)) found lower detector sensitivity after a return. The before/after contrast cannot say who reacted to whom.

- **Transfer to the CETI 2022–23 remote recordings** ([@lemonleks in #1068](https://github.com/DenisSergeevitch/whales2human/pull/1068); both scripts imported unchanged by SHA-256; the holdout rule frozen, with recording encounters in place of dates; listeners told apart by audio pulse interval as in #1056).
  - Primary: 26 starts vs 25.4 expected, HR 1.11 (profile 0.69–1.76), **inconclusive** under the frozen rule (upper bound above 1.5).
  - Lag split: 6 vs 7.16 at 0–0.2 s and 20 vs 18.27 at 0.2–1 s. The same fit shows the post-coda shortage of #465 (end-cue HR 0.45, 0.25–0.77).
  - Remote cues are by construction at least 0.10 ms from the listener's interval. Treating unknown codas differently gives HR 0.80–1.00.
  - *Corrected after review (#737), following @lemonleks's later correction in [#1068](remote-join.md) and [T-1081](listener-rule.md#what-this-changes-for-the-remote-results):* an earlier version of this bullet said the comparable tag figure is 2.14 (cues unlike the wearer, or unknown) and cited a post hoc z-test against the 2018 holdout (z 2.17, p 0.03). Neither is like-for-like. 2.14 and the holdout's 2.10 use wearer labels; the z-test was unplanned, its p nominal, and it compares against all labelled tag onsets. Putting the 2014–2016 tags through the same pulse-interval listener rule gives HR 1.43 (0.88–2.32) or 1.71 (1.15–2.54), and #1068's 1.11 (0.69–1.76) includes both (p 0.47 and 0.18; their figures, not recomputed here). By @lemonleks's own reading, #1068 therefore does not count against T-737.
  - Caveats: listener identity is inferred, and overlapping codas missed on remote recordings (#129's overlap deficit, 0.794) could hide joining. This does not show the tag excess is an artefact.
- **Measured-unlike cues only** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/737), post hoc; [plan](https://github.com/abarsegov/whales2human/blob/af21e1b36480abd4a46fd7878698b8c74699756e/experiments/known-intervals-plan.md), [counts and replay](https://github.com/abarsegov/whales2human/blob/f7b3f2ff34390885c582c3c86cdd1cd16c917b46/experiments/known-intervals.md)). On S19A, 159 of the 160 exposed starts behind the 2.14 "unlike or unknown" figure already have a measured mismatch. Splitting out unknowns: measured unlike (> 0.10 ms) 159 vs 90.49 expected, HR 2.119 (delete-date 1.535–2.925) with both other onset indicators, 2.027 alone; held-out gain +0.0283 / +0.0247 nats per start, positive on 13 of 14 dates. On May 2018 with the #1056 audio screen, 15 of 21 pooled exposures lack a reliable interval; only 6 measured mismatches remain vs 5.04 expected (HR 1.078 alone), which gives little precision there.
- **Clicks marked for both whales** ([T-2538](double-marks.md), [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538), 24 December 2026). With every shared click deleted from *both* codas the ratio is 2.41 (2.00 to 2.89). The 1.99 of the shared-click screen is probably too strict: leaving out as many overlapping codas without a shared click gives 2.06. Whether 2.54 is somewhat inflated stayed undecided. Same recordings, no person has checked it.

- **When the pulse measurements were available** ([T-2616](../failed/join-pulse-clock.md),
  @Serouce). Of the 159 starts above, 48 had a third click of the
  dissimilar cue before the wearer started. With a prior reference
  and estimated attachment, 40 retained the pulse difference using
  three timely readings, 80 using two and 120 using one. This limits
  the interpretation of the pulse split. The onset result reproduces.

## What this does and does not show

- **Consistent with** the wearer starting into a coda that has just begun more often than its own rhythm and the surrounding activity predict. Two-way overlap is a conditional reading: it holds only if #548's reverse excess, now HR 1.38 (0.82–2.30) with per-voice baselines and without codas near the wearer's pulse interval, is confirmed (*corrected after review*; the earlier version said each whale does this). It does **not** identify a reaction, a cause or a meaning. Much of the excess comes within 0.2 s of the onset's arrival on the tag. That alone does not separate a reaction from shared anticipation.
- **Strongest limitation: annotation coverage of other voices.**
  - Non-wearer codas are partly annotated.
  - Annotators may mark other voices more completely near the wearer's own codas, which could raise O.
  - Overlapping trains may be split or assigned differently.
  - The shared-click screen and the pulse-interval split reduce, but do not exclude, these explanations.
- **What enters at time t:** the cue uses only the first click of the other coda, which has arrived by t. None of that coda's later clicks, its click count or its end is used. The self-tests check that changing clicks after t leaves every covariate unchanged. All other covariates use only codas that have ended by t. One exception: a flag is decided from a row's full gaps. Censoring at a flagged row's start therefore uses that row's later clicks. It affects 5 of 1,002 intervals.
- **Shared triggers:** both whales could start in response to a third sound or event that the model does not see.
- **Reused recordings:** the same DSWP tags were used by #104, #465, #548 and many others. This is exploratory, not a replication. Several whales were tagged more than once.

## Next decisive test

- Freeze this model and the #548 model together on recordings not used before, with complete annotation of non-wearer codas checked from audio.
- On localized pairs, separate onsets the wearer could already have heard from those it could not. A reaction predicts an excess only for heard onsets. Shared anticipation predicts both.

## Boundary and assignment audit

On the same spent S19A tags, symmetric cluster and annotation-span guards leave a lag/lead hazard ratio of 1.56 (date jackknife 1.14–2.12; 1.37 without 2015-03-02), close to #865's 1.57. Removing shared clicks and wearer-like pulse intervals lowers it to 1.34. A post hoc fit on the same 930 starts that excludes only comparison moments within one second of a wearer start gives 1.09 (0.58–2.05), or 0.81 without 2015-03-02. This retrospective restriction uses future information and shows sensitivity to the choice of comparison moments. Future other-voice onsets are associated with wearer starts (HR 1.95 in the primary fit and 3.35 with the isolated comparison moments). [Audit, ablations and replay](../../experiments/wearer-onset-direction/README.md) · [#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715).

After review, eight of nine disputed sw106a marks contributed guarded starts. Omitting their outcomes, censoring at disputed marks, reassigning all nine or removing sw106a gave ratios from 1.52 to 1.59. [Review sensitivity and replay](../../experiments/wearer-onset-direction/README.md#post-hoc-review-of-nine-disputed-wearer-assignments).
