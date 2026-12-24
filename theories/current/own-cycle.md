# T-465 · Does the reply shortage survive the wearer's own calling cycle?

Status: **supported on its frozen gates (reused recordings, exploratory); the residual is not
robust to post hoc alternatives.** This is an open question, not a discovery.

**Most of the known reply shortage is the tag wearer's own pause after it calls.** Holding
that pause fixed accounts for 135.3 of the 157.8 missing starts (86%; 80% on the log scale;
earlier version 135.5 of 158.0, before the [rotation correction](#rotation-null-correction-after-review)).
Under the frozen model a smaller residual remains (0.78×). Reasonable post hoc alternatives
put it near 0.89–0.95×, with intervals that include 1
([second review](#post-hoc-diagnostics-after-the-second-review)). We do not claim a robust
residual. *Added 23 December 2026:* leaving out one wearer at a time, by a
stricter rule, widens the frozen range from 0.63–0.96 to [0.60–1.02](one-whale-ranges.md), which
includes 1. (Earlier version of this summary: "A smaller part remains once that pause is held
fixed.")

Earlier work found that whales seldom start a
coda in the 2 s after another whale's coda ends: about half as often as chance
([#104](https://github.com/DenisSergeevitch/whales2human/pull/104),
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)). On the S19A tags the
same comparison against rotated other voices gives **135 wearer starts against 292.8
expected (0.46×;** earlier version 293.0, see the [rotation correction](#rotation-null-correction-after-review)). If instead we compare moments at the **same time since the wearer's own
last coda ended**, on the same tag, the expectation falls to 157.5 (**0.86×**). With other
voices' recent activity and the wearer's own recent calling in the model, the wearer's start
rate in those 2 s is **0.78×** that of other moments at the same point in its own cycle
(date jackknife 95% interval 0.63–0.96; none of 499 rotations gave a coefficient as low,
p 0.002).

Under the frozen model the pattern is **consistent with** the wearer holding back after
another whale's coda. That reading does not survive the post hoc diagnostics below. Timing
alone also cannot show who adjusts: another whale could equally time its codas to end when the
wearer is about to stay quiet. The gain as a forecast is tiny: **+0.0014 nats per start**
on held-out dates, positive on 7 of 12 scored dates.

**After review (post hoc):** the shortage persists, but the forecast gain depends on how local
the comparison is. When each start is compared only with intervals from the **same activity
cluster** on the same tag, the hazard ratio is 0.74, and the held-out gain turns **negative
(−0.0012 nats per start)**. It is −0.013 on the dominant date 2015-03-02, and 7 of 12 scored
dates stay positive. The frozen verdict below is unchanged. The positive forecast value it
records does not survive this more local comparison
([details](#post-hoc-control-after-review-same-cluster-risk-sets)).

@Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) ·
[plan, frozen before scoring](../../experiments/own-cycle-plan.md) ·
[scorer](../../experiments/own_cycle.py) · [independent checker](../../experiments/own_cycle_check.py) ·
[how to reproduce](../../experiments/README.md#own-cycle-shortage). Parent:
[T02 shared rhythm](shared-rhythm.md). Related: #104, #124, #138, #213, #359, #404.

**Rivals named in the second review.** [#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
(T-124, @siriusfreak) reported two things that compete with the cue. Both figures are as the
reviewer reports them; we did not recompute them here.

- An **overlap excess**: wearer starts overlapping another coda, 283 against 165.9 expected
  (O/E 1.706).
- **Same-voice near codas**: 38% of "other" codas near the wearer were the same voice.

Both rival a listener holding back. Starts may shift *into* a running coda rather than be
withheld after it ends. Or "other" codas near the wearer's own pulse interval may be the
wearer's own codas.

## Why the comparison matters

A rotation keeps the wearer's codas where they are and moves the other voices. Other whales
often call soon after the wearer finishes. Their codas then end while the wearer has only just
stopped calling, and a whale that seldom restarts within seconds of its own coda would show a
"shortage" after codas it never reacted to. [#359](https://github.com/DenisSergeevitch/whales2human/pull/359)
matched time since a local voice's own last *start* on S01 and reported, as a side count, that
the 0.25–2 s shortage "remains partly unexplained" (73 vs 89.06). Here the recipient is the
identified tag wearer. The clock is the time since its own last *end*. The test was frozen in
advance and scored as a forecast.

## The test

- **Data.** [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, 23 tag views.
  Dates come only from the `Date` column of [S01](../../SOURCES.md#s01-dominica-dialogues)
  `DominicaCodas.csv`, joined on `codaNUM2018`. sw115b, sw133b and sw134a are in 2016.
- **Case.** A wearer silence interval: from the end of a wearer coda (`Focal` = 1) to the
  wearer's next coda start, followed for at most 60 s. Follow-up is censored at the end of
  the activity cluster, because no annotated wearer start is not the same as silence. It is
  also censored where an other-voice coda of unknown end (more than 40 clicks) could still be
  running.
- **Cue at time t.** An annotated other-voice coda ended in (t − 2, t]. Only codas finished by
  t enter any covariate.
- **Rivals.** Each tag has its own free baseline hazard over elapsed time since the wearer's
  own last end (the own cycle). The model also includes other voices' coda endings in
  (t − 60, t − 2] and the wearer's own coda endings in (t − 60, t].
- **Model.** Stratified proportional hazards, ridge λ = 1, leave-one-date-out scoring, a
  date jackknife and 499 seeded within-cluster rotations of the other voices.
- **Cross-view duplicates.** Wearer codas that also appear on another tag of the same day
  (same click count, every gap within 2 ms) are flagged on both sides (457 rows). Any interval
  whose origin, target or 60 s history touches a flagged row is dropped: **372 intervals**.

## Counts

1,580 candidate wearer rows: 157 on sw133b (no wearer labels), 2 of unknown end, 372 removed
by the duplicate rule, 0 own overlaps, 6 starting inside an unknown-end other coda, 47 with no
follow-up before the cluster ended, **996 retained** (sum 1,580). Of these, 959 end in an
annotated wearer start (events) and 37 are censored.

| Date | Tags | Intervals | Wearer starts | Starts within 2 s of an other end (O) | Expected at equal own elapsed time (E_own) | Held-out gain (nats/start) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a, sw106b | 77 | 73 | 3 | 6.27 | +0.0079 |
| 2014-04-24 | sw114b | 24 | 23 | 7 | 4.31 | −0.0334 |
| 2014-04-29 | sw119a | 2 | 2 | 0 | 0.00 | (not scored) |
| 2015-03-02 | sw061b | 393 | 378 | 82 | 89.26 | −0.0000 |
| 2015-03-19 | sw078a, b, c | 60 | 60 | 8 | 9.46 | +0.0014 |
| 2015-03-26 | sw085a | 189 | 184 | 13 | 20.21 | +0.0066 |
| 2015-03-31 | sw090a, sw090b | 59 | 59 | 2 | 7.55 | +0.0155 |
| 2015-04-01 | sw091a, sw091b | 23 | 21 | 2 | 3.54 | +0.0138 |
| 2015-04-07 | sw097a | 15 | 13 | 3 | 3.87 | +0.0077 |
| 2015-04-10 | sw100a, sw100b | 69 | 67 | 10 | 8.68 | −0.0089 |
| 2016-04-12 | sw103a | 42 | 40 | 1 | 2.95 | +0.0093 |
| 2016-04-24 | sw115b | 7 | 6 | 1 | 0.65 | (not scored) |
| 2016-05-12 | sw133a | 19 | 18 | 0 | 0.00 | −0.0028 |
| 2016-05-13 | sw134a | 17 | 15 | 3 | 0.79 | −0.0427 |
| **All** | 20 tags | **996** | **959** | **135** | **157.54** | **+0.0014** |

The counts are cases, not animals. The dominant tag sw061b (one whale, one date) holds 378 of
959 starts and 82 of 135 cue starts. Several whales were tagged more than once (for example
FORK on sw078a, sw085a and sw090b), so tags are not independent animals. The per-tag table is
printed by the replay command.

## Verdict against the frozen gates

| Gate | Result |
| --- | --- |
| Premise: shortage against rotations | O/E_rot 0.461 (135 vs 292.84; earlier version 293.02) |
| Coefficient in the predicted direction | β_cue = −0.2473, hazard ratio 0.781 |
| Rotation null (lower tail) | p 0.002 (0 of 499 rotations ≤ observed; median rotated β +0.0777; earlier version +0.0774, also p 0.002) |
| Held-out gain > 0 | +0.001436 nats per start |
| Gain > 0 on at least half of scored dates | 7 of 12 |
| Without the dominant date, removed from training and refitted | β_cue = −0.3259 (HR 0.722) |

**Supported**, as frozen. Date jackknife: SE 0.107, hazard ratio 0.63–0.96.

### Rotation null: correction after review

@RenatBogdanov pointed out in review of #465 that the rotation null was not like-for-like.
The observed design drops every interval whose origin, target or 60 s history touches a
duplicate-flagged row, so no flagged row is ever a cue or other activity for a retained
interval (we counted 0 cue and 0 activity window hits). The rotation, however, shifted all
complete non-wearer rows, the 159 flagged ones on case tags included. In 20 test rotations
a flagged row fell in a cue window about 4 times and an activity window 55 times per
rotation (pairs of risk interval and time). This is an implementation correction, done as
in T-516 (#516). Flagged non-wearer rows now stay at their observed ends in every rotation.
Unflagged rows move as before, and the draw order and seed are unchanged. Both scripts have
the fix and a synthetic self-test.

| Rotation null (499) | E_rot | O/E_rot | Median rotated β (checker mean) | p_lower | p_upper | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Corrected | 292.84 | 0.4610 | +0.077669 (+0.074740) | 0.002 | 1.000 | supported |
| Earlier version | 293.02 | 0.4607 | +0.077372 (+0.074323) | 0.002 | 1.000 | supported |

The verdict does not change. The observed coefficient (−0.247) is still below all 499
rotated ones. The observed cohort, coefficients, gains and jackknife are not affected
because they never use the rotation. Under `--posthoc-censor` the rotation also gives
E_rot 292.84 and p 0.002.

Sensitivity (not used for the verdict): cue window (0.25, 2] s gives HR 0.679 (O 105 vs E_own
137.6). Dropping the own-activity covariate gives HR 0.792. Without sw061b, which is the same
as without its date, HR is 0.722 on 581 starts.

## Post hoc check after self-review

The frozen rule also dropped an interval when a flagged row started **later**, inside its
follow-up, so it used marks from after the prediction time to choose the cohort. Under a
post hoc rule (`--posthoc-censor`), a flagged row excludes an interval only if it is W itself
or starts by the origin and touches the 60 s before it. A flagged row that starts later,
within follow-up and including a flagged target, censors follow-up at its start. A flagged
next wearer row that lies beyond follow-up is ignored.

The result: **1,002 intervals** are retained (6 more than frozen, all censored; 363 removed
by the duplicate rule), with the same 959 starts and 135 cue starts. E_own is 158.40, HR
**0.776** (jackknife 0.621–0.968), rotation p 0.002, held-out gain **+0.001496**. Without
2015-03-02 the HR is 0.711. With same-cluster risk sets on this cohort, the HR is 0.731 and the
gain is −0.00105. The verdict is still **supported**. The frozen numbers above are unchanged.

Earlier version of this check, corrected after review by @vezmenov: it still excluded the
interval at the origin whenever the **next** wearer row was flagged, even when that row lay
beyond follow-up (in a later cluster or more than 60 s on). That is a look-ahead. That
version gave 998 intervals (370 removed), E_own 157.46, HR 0.782 (jackknife 0.634–0.963),
p 0.002 and gain +0.001431; without 2015-03-02 the HR was 0.723. Whole-call duplicate flags
remain retrospective in every version: a coda is flagged by matching its full click train
on another tag.

## Post hoc control after review: same-cluster risk sets

Suggested by @vezmenov in review of #465 (not in the frozen plan, so not used for the
verdict). The frozen risk set for a start holds every interval on the same tag that is still
followed at the same elapsed time, which can include intervals from activity clusters many
minutes or hours away. This control keeps the same 996 intervals, clocks, covariates, λ = 1
and leave-one-date-out folds. Only the risk sets change: for each start, the comparison
intervals must come from the same tag **and the same 30 s activity cluster** and still be
followed at that elapsed time. The 60 s covariate lookups stay as defined on the tag.

Of the 959 starts, 904 have at least one competitor and 548 have a cue contrast (some
interval in the set differs from the others in z). O is 135 against E_own 160.26 (0.84×), and the
fitted hazard ratio is **0.739** (frozen 0.781). The held-out gain is **−0.00119 nats per
start** (frozen +0.00144), positive on 7 of 12 scored dates. The 378 starts of 2015-03-02 give
−0.0132. The mean over the other 581 held-out starts is +0.0066, but that is the same folds
summed differently, not a refit without that date.

| Risk set | O | E_own | Hazard ratio | Held-out gain (nats/start) | Scored dates > 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen: same tag | 135 | 157.54 | 0.781 | +0.00144 | 7 of 12 |
| Post hoc: same tag and cluster | 135 | 160.26 | 0.739 | −0.00119 | 7 of 12 |

Reading: within the wearer's own cycle, the shortage after another coda's end does not depend
on how local the comparison is. The small positive forecast gain does: smaller, local risk sets
pose a different prediction task, and there the cue does not help on held-out dates overall.
Rotation p and the jackknife were not recomputed for this control. Both scripts print it
(`POST HOC same-cluster risk sets`) and agree to every printed digit.

## Post hoc diagnostics after the second review

@siriusfreak recounted #465 from the plan with separate code and reproduced the frozen
numbers. They then asked for the sensitivities below. None is in the frozen plan, and none
changes the verdict. All are **post hoc**, and the analysis choices in them are ours: the
signature, bins, tercile cuts, seeds and resample counts. Run on the frozen 996 intervals:
`own_cycle.py "$D" --posthoc-review` (block `== POST HOC review diagnostics`). The
independent checker was not extended to these lines. Our numbers come from our own code.
Where they differ from the review's, both are given.

**Which post hoc censor reading.** The page uses the literal reading. A flagged row excludes
an interval only if it is W itself, or if it starts by the origin and touches the 60 s
before it. A flagged next wearer row beyond follow-up is ignored. That gives the **1,002
intervals** above (HR 0.776). Under this reading the held-out gain is positive on **7 of 12**
scored dates; 2015-03-02 is −0.0004. The 8 of 12 the review quotes belongs to the earlier
998-interval version.

**Rotation draw order (clarification, not a change).** The plan says "Clusters with L = 0 are
not rotated". It does not say whether such a cluster still takes a draw from the shared
generator. In the scorer and checker it does not. Each of the 163 clusters with L > 0 takes
one `randrange` per rotation, in tag then cluster order. The single L = 0 cluster takes
none. E_rot 292.84 (earlier version 293.02) depends on this reading.

**How much is the own clock.** Against rotations 157.8 starts are missing (292.84 − 135).
Matching own elapsed time accounts for 135.3 of them: 86%, or 80% on the log scale. The
review gives 136.8 of 159.3; with the frozen E_rot and E_own we get 135.3 of 157.8 (earlier
version, before the rotation correction: 135.5 of 158.0, E_rot 293.02).

**Cue age.** This is time from the latest other-voice end to the wearer's start.

| Cue age | O | E_rot | O/E_rot | E_own | O/E_own |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–0.25 s | 33 | 38.78 | 0.85 | 22.39 | **1.47** |
| 0.25–1 s | 41 | 112.61 | 0.36 | 57.29 | 0.72 |
| 1–2 s | 61 | 141.45 | 0.43 | 77.87 | 0.78 |

E_rot after the rotation correction. Earlier version: 38.81, 112.69 and 141.52; the ratios
round the same.

At matched own time the first 0.25 s is an **excess**, and the frozen (0, 2] window mixes it
into the deficit. The review's last row (O 70, 0.46, 0.85) cannot be right, because its O
values sum to 144 rather than 135. Ours sum to 135.

**Other codas close to the wearer's pulse interval.** We use the rule of
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71). A coda's IPI is the median of
its positive `IPI1`–`IPI40` (65535 is missing). The tag's signature is the median over all
its wearer rows (at least 10). A coda is "near" if its IPI is within 0.10 ms of the
signature, inclusive and exact.

The signature uses the whole tag, including codas after the prediction time, so this is a
diagnostic, not a forecast. 805 of 2,302 complete other codas on case tags are near (35%;
the review counts 787). They make up most other codas on sw090b (153/255), sw106b (28/32)
and sw134a (19/25).

| Cue built from | O | E_own | O/E_own | HR | Date jackknife | Date bootstrap (200) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| All other codas (frozen) | 135 | 157.54 | 0.857 | 0.781 | 0.633–0.963 | 0.557–0.951 |
| IPI-near codas removed | 110 | 110.97 | 0.991 | **0.946** | 0.777–1.152 | 0.614–1.104 |
| IPI-near codas alone | 30 | 51.72 | 0.580 | 0.546 | 0.405–0.736 | 0.363–0.767 |

We also removed the same number of complete other codas from each tag at random (100 draws).
The median HR was 0.824, with a range of 0.688–0.974. 1 of 100 draws reached 0.946
(P ≈ 0.02). The review reports about .04–.05. So the residual concentrates on IPI-near codas
more than random removal would produce. Removing them leaves no shortage at matched own time
(O/E_own 0.99). There are two readings, and these data cannot separate them:

1. **Mislabelled own codas.** The IPI-near "other" codas are partly the wearer's own codas
   labelled as another voice. On this reading the residual is own-cycle timing, and H_own
   explains the whole shortage. This matches T-124's report that 38% of near codas were the
   same voice.
2. **Similar-sized companions.** They are other whales whose size is close to the wearer's.
   On this reading there is a real shortage, but it is concentrated after those companions'
   codas.

**Finer baselines.** These use the same covariates and λ, with smaller strata:

| Strata (free baseline per) | HR | Date jackknife | Date bootstrap (200) |
| --- | ---: | --- | --- |
| Tag (frozen) | 0.781 | 0.633–0.963 | 0.557–0.951 |
| Tag × activity cluster | 0.739 | 0.437–1.249 | 0.442–0.862 |
| Tag × cluster × previous-gap tercile | 0.894 | 0.601–1.330 | 0.568–1.018 |

The previous gap is the wearer's own last silence, from its previous coda end to the start
of W, so it is known at the origin. Tercile cuts are 3.063 and 4.263 s. The 19 intervals
without a previous gap form their own level. With these finer strata the jackknife interval
includes 1. The review got 0.917 for the tercile version with its own cuts.

**Another coda still running at t.** This covariate is known at prediction time: an other
coda that started by t and has not yet reached its last click. Adding it gives HR(running)
**2.37** and moves the cue to **HR 0.885** (jackknife 0.705–1.111). Running codas are rarer
at cue moments: 10.6% of cue risk pairs against 17.3% of non-cue pairs. 251 of the 959
starts begin while another coda runs. So part of the shortage *after* an end is an excess
*during* the coda. That is the same direction as T-124's overlap excess.

**Own elapsed time.** If we split the cue at 3 s since the wearer's own end, the HR is
**1.20** before and **0.575** after. By band, O/E_own is 1.18 for 0–3 s (68 vs 57.5), 0.65
for 3–10 s (53 vs 82.2) and 0.78 for 10–60 s (14 vs 17.9). The residual therefore does not
sit at short own-elapsed times, as a refractory pause would. It sits at 3–10 s.

**Units.** There are 20 tags on 14 dates. sw061b alone gives 82 of 135 cue starts (61%) and
HR 0.805; the other 19 tags give 0.722. The date bootstrap of the frozen HR is 0.557–0.951,
which comes close to 1.

**Reading.** The frozen gates pass, and the verdict stays **supported as frozen**. The
residual is not robust to reasonable alternatives, though:

- without IPI-near cues it is HR 0.95, at O/E_own 0.99;
- with a finer baseline it is 0.89, with an interval that includes 1;
- with a running-coda covariate it is 0.89;
- it reverses into an excess in the first 0.25 s and the first 3 s.

We therefore withdraw the wording "a smaller, significant residual … consistent with
holding back". These data support only the first part of the result: most of the
rotation shortage is the wearer's own pause.

## Third-party checks (not recomputed here)

These are reported by their authors on #465 and were not recomputed in this repository. They are listed so that the evidence is in one place.

- **Date deletions with both controls** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904337767)). This combines the literal post hoc censor with same-cluster risk sets, then removes each date from training and testing and refits. The pooled result is HR 0.731 and held-out gain −0.001049 nats/start. HR stays below 1 under every deletion (0.555–0.774). Only 2015-03-02 reverses the pooled gain sign: without it the gain is +0.009254. Our reading is unchanged. The shortage is stable, and the forecast gain depends on one date and on how local the comparison is.
- **Audio check of cue/return pairs** (@abarsegov). Both calls could be placed in the S07 audio for 4 of the 135 cue-positive starts, all on sw061b. Two pairs had enough clicks, and their channel delays differed by 0–1 samples. Similar delays can come from different whales, and none of the four tests the IPI-near subset. The source question (misassigned wearer calls vs similar-sized companions) stays open.
- **Waveform pulse intervals and the IPI-near split** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7911931213), with #748's estimator).
  - With click marks and caller labels held fixed, changing only the inter-pulse intervals cannot change the full fit, which stayed at HR 0.781. It can only move calls across the 0.10 ms split.
  - Replacing the table IPI with all 99 available waveform estimates (17 calls change group) gives HR 0.944 excluding near and 0.548 near only. The table gives 0.946 and 0.546. Only 6 of 135 exposed starts had a mapped cue.
  - In a simulation with 22.5% independent IPI errors across tags, the median HR excluding near was 0.889 (0.837–0.946 over 200 draws) and near only 0.580 (0.464–0.704). The near-only HR stayed lower in every draw.
  - A deliberately adverse, outcome-aware construction reverses the near-only sign: doubling the IPIs of 32 near calls that never cued a start gives HR 1.007 near only and 0.770 for the complement. This shows the limit of the independent-error assumption, not that those calls were wrong.
  - Their conclusion: keep the current caution about the residual. Independent caller attribution is still needed.
  - **Follow-up on the 32 doublings** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/465)). Seven of the 32 could be matched to stereo recordings, all on sw061b, 2 March 2015. Four supported the table spacing, three were inconclusive, and none supported doubling. Every one of the 32 changes is needed for the reversal: restoring any single original value brings the near-only HR back to 0.959–0.991, and keeping the four audio-supported values gives 0.924. This weakens that specific error pattern. Other combinations, systematic misattribution and the 25 unmatched calls remain open.
- **When the other call began relative to the wearer's pause** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/465), [plans and replay](https://github.com/abarsegov/whales2human/blob/b133c784a44ff4a53ffedef9864a3ee0e71159f2/experiments/turn-origin-results.md)). Splitting the cue at the wearer's preceding last click: calls that had yet to begin give 111 starts vs 131.80 expected, HR 0.764 (0.641–0.911); calls already underway give 0.865 (0.497–1.506); calls already finished give 1.033 (0.374–2.852). Most of the shortage comes from calls that began during the pause, which rules out an explanation based entirely on calls already in progress or finished.
  - Limits: the out-of-date gain was +0.00198 nats per start (9/14 dates) but −0.00283 with equal date weights; within activity clusters HR 0.746 (0.504–1.105). On the #516 May dates, the rule using annotated ends gained on both, but a rule using only a 250 ms gap since the latest available click lost on both, so a labelled end may carry information a listener does not yet have.
- **Who adjusts: pre-committed ends** ([@lemonleks in #901](https://github.com/DenisSergeevitch/whales2human/pull/901), plan frozen before scoring, independent recount matched; this model imported unchanged and reproducing HR 0.776, with running and onset covariates from #737, S19A pooled with S04). The cue is split by whether the other coda began before the wearer's own coda ended, so no caller could have timed it to the pause.
  - Pre-committed ends: O 30 vs E_own 34.6, HR 0.91, two-sided rotation p 0.056 (frozen cut 0.05); 0.75 without 2 March 2015, 0.64 on S04 and 1.03 on S19A alone.
  - Only 11 of 308 such ends fall more than 1 s after the wearer's end. In the first 3 s, with running and onset covariates, neither kind of end shows a shortage or an excess (pre 0.94, post 1.05).
  - After 3 s: 89 starts vs 122.4 expected (HR 0.64, 0.50–0.82). *Updated after their review:* this is a re-run of this page's own 3 s split (1.20 before, 0.575 after) with S04 and the running/onset terms added; #901 labels it exploratory and does not claim it as a finding. The rotation p 0.056 is not a near miss: the rotation null of β_pre is centred near +0.28, and the smallest pre-committed HR the test could detect is about 0.45–0.61.
  - Frozen verdict: not separable. Their suggested next lever: the other whale's own rhythm measured on its own tag (paired tags, as in #208), although #979 found that #208's own-tag instrument rests on only one S19A pair (sw091a/b).
- **Do withheld starts come back?** ([@lemonleks in #929](https://github.com/DenisSergeevitch/whales2human/pull/929), plan frozen before scoring, independent recount matched; this model imported unchanged on #901's pooled S19A + S04 cohorts). Bands of time since the latest other-coda end in the wearer's silence:
  - 0.25–2 s: HR 0.79 (date jackknife 0.64–0.99), rotation p 0.002, which is the shortage reported here.
  - 2–4 s: HR 1.26 (0.97–1.64), rotation p 0.022; the 0.5 s profile peaks at 3–3.5 s (1.55) and 3.5–4 s (1.74).
  - Frozen verdict "withheld starts return" (catch-up fraction C 1.25). *Updated after their review:* the 2–4 s hazard ratio is 1.40 without 2 March 2015 and 1.24 on the 2018 tags alone; these are hazard ratios, not values of C. C itself is not precisely estimated: its date jackknife includes 0, and @siriusfreak found C undefined in most rotations. #929 now describes the result as a shortage, then an excess, timed from the other coda's end, and leaves open who sets that timing.
  - Sensitivities: counting only time with no other coda begun since the end gives 1.37, so the excess is not joining (#737); previous-gap strata weaken it most (1.15); the caller check moves the shortage to 0.88 but leaves the excess at 1.24.
  - In post hoc synthetic worlds where the wearer ignores the others, a shared tempo and unannotated or mislabelled wearer codas do not produce this shape. A caller that foresees the wearer's restart does, so that rival stays open. Band edges follow #138, so this is exploratory with respect to encounters.
- **How specific is the pulse-interval caller check?** ([@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/465), exploratory, no frozen plan). A coda mislabelled from the wearer cannot overlap the wearer's own annotated coda.
  - S19A: 250 of 791 IPI-near non-wearer rows overlap an annotated wearer coda (0.32), against 418 of 1,507 farther rows (0.28). So at least a third of the near codas the check removes are another whale's. Per tag it varies: sw061b 0.43 vs 0.25 and sw085a 0.72 vs 0.30, but sw090a 0.07 vs 0.37 and sw106a 0.11 vs 0.33, where mislabelled wearer codas would show.
  - Paired tags often share the signature (sw106a/b 2.838 vs 2.829 ms, sw119a/b 2.942 vs 2.925 ms, sw100a/b 3.150 vs 3.242 ms), so on those pairs the check also removes the other tagged whale's codas.
  - S04 with audio: near non-wearer codas are louder (30% vs 13% at least half the wearer's median click level); of the loud ones that overlap a wearer coda, none repeats the wearer's clicks at one delay, so they are close companions calling at the same time, not echoes or duplicate rows.
  - **Their reading, which qualifies the summary above:** the check mostly removes genuine close companions rather than mislabelled wearer codas, except perhaps on sw090a and sw106a. "The caller check erased the residual" may therefore mean the S19A shortage is carried by companions with the wearer's pulse interval. On S04 it is not (#738: 0.64× after removing them).
  - Qualifications ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/465), [derivation and replay](https://github.com/abarsegov/whales2human/blob/08b6ea88b7b4ae086024ef9f48632c652b26e245/experiments/paired-signatures-results.md)): on sw119a/b, excluding the 37 calls credited to both tags (#979) moves the reference medians to 3.154 / 2.933 ms, but even the full range of attainable references changes zero scored cues in this sample. The near count is 805 by exact inclusive arithmetic (787 with float medians, 776 with a strict cutoff; 791 not reproduced). Allowing any subset of the 29 exact boundary calls, the near-removed HR stays between 0.781 and 1.

- **Wrong labels or holding back?** ([@lemonleks in #1232](https://github.com/DenisSergeevitch/whales2human/pull/1232), [T-1232](wrong-labels.md), plan frozen before scoring, independent recount matched). In simulated recordings in which nobody responds, this measure gives a median of 1.14, not 1. Real starts are 0.58 after codas near the wearer's pulse interval and 0.93 after the others. About 10% wrong labels would make that pattern. A wearer that holds back only after whales of its own size would too. One that holds back after every coda would not (p 0.004). The overlaps cannot exclude so many wrong labels, but speak against them. [T-1315](hidden-beat.md) then found only 5 of 207 near codas on the wearer's own beat, so scattered wrong labels are not the main reason.
- **Same model on CETI 2022–23 remote recordings** ([@lemonleks in #1056](https://github.com/DenisSergeevitch/whales2human/pull/1056), frozen plan, independent recount). Listeners are told apart by an audio-measured pulse interval, with cues at least 0.10 ms from the listener. Under the frozen rule the shortage is supported: 20 starts vs 33.0 expected, HR 0.44 (encounter jackknife 0.23–0.83). Fragile post hoc: possibly missed quick codas give 0.53–0.61, most events fall on what is probably one day, and the identity rule mixes wearers when applied to tags.
- **Caller check on the 2018 tags with audio-measured intervals** ([@lemonleks in #1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)). 125 of 170 measurable other codas fall within 0.10 ms of the wearer, and the frozen reading is "erased" (HR 0.94, 0.64–1.38). But this page's matched random-removal null (seed 465, 100 draws) reaches that HR 12–31% of the time, and the worksheet check's 0.644 is not specific either (P 0.188). So on S04 neither version of the check is informative, unlike the S19A result here.

## Limits

- **Reused recordings.** These tags have been studied many times, including by #104 and
  #124. This is a new test on old data, not a replication.
- **Who adjusts.** A residual of 0.78× at matched own elapsed time is what a holding-back
  listener would produce. It is also what other whales would produce if they timed their
  codas to end just before the wearer's quiet spells. Timing cannot separate the two. After
  the second review (post hoc), the residual itself is fragile. It falls to 0.95× without
  other codas near the wearer's pulse interval, which may be the wearer's own codas. It falls
  to 0.89× with finer strata or a running-coda covariate.
- **Coverage.** Wearer starts come from annotation, and no source documents that the wearer
  annotation is complete. A gap without a wearer mark is unannotated time, not evidence that
  the wearer was silent. Missing wearer marks inside a cluster would lengthen intervals. [#404](https://github.com/DenisSergeevitch/whales2human/pull/404)
  found no unmarked wearer codas after other codas in other (2018) audio, but this was not
  checked here.
- **Source of the cue.** An "other-voice end" is an annotated non-wearer coda on the
  wearer's tag. The wearer need not have heard that coda as marked.
- **Small forecast value.** The cue reorders risk within the wearer's own cycle by only
  0.0014 nats per start, and the dominant date gains nothing (−0.00005). With same-cluster
  risk sets (post hoc) the gain is negative (−0.0012), so we do not claim forecast value.

## Next test

On recordings not yet used (for example new paired tags), freeze the same own-cycle model and
test whether any residual holds. Freeze these with it, chosen here post hoc: the cue window
(0.25, 2] s, the running-coda covariate, and a caller check that removes codas within
0.10 ms of the wearer's pulse interval using a signature from training codas only. (Earlier
version: "test whether the 0.7–0.8× residual holds".) To separate who adjusts, use cases where the other
whale's coda length was set before the wearer's own pause began. One example is a long coda
already started before the wearer finished. Also verify wearer-mark completeness from the
audio.
