# T-865 · Does the wearer start into an onset it heard, or one it has not heard yet?

**Question.** [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) reports that a tagged
sperm whale (the *wearer*) starts a coda about 2.5× as often in the second after another
whale's coda begins as at other moments with the same time since its own last coda. Is that
information carried by the sound the wearer heard? Or do wearer starts and other whales'
onsets simply bunch together in time?

**Test.** The tag sits on the wearer, so an onset reaches the wearer when it reaches the tag.
An onset that arrives in the second **after** the wearer starts cannot have been heard when
it started. We put this *lead placebo* in the same model as the #737 cue (an onset in the
second **before**) and compared them. First on the 2014–2016 tags (S19A, 959 starts), then
once on the May 2018 tags (S04, 248 starts).
[S19A plan](../../experiments/lead-placebo-plan.md), frozen in
[`f36bff67`](https://github.com/DenisSergeevitch/whales2human/pull/865/commits/f36bff674bb058d9aaa15bf5b69de2cc91102842) ·
[May plan](../../experiments/lead-placebo-may-plan.md), frozen in
[`ec374e61`](https://github.com/DenisSergeevitch/whales2human/pull/865/commits/ec374e612ad722e4375e7b099f8fdf90526c67ab) ·
Owner @YevgeniyMovsesov, [PR #865](https://github.com/DenisSergeevitch/whales2human/pull/865).

**Range audit, 22 December 2026.** The lead of the heard onset is [fragile](lead-placebo-interval.md): its range widens from 1.12–2.19 to 1.02–2.39, a sensitivity range and not a calibrated 95% one, and chance reaches a lead this clear in 3 to 6% of planted worlds where dates or whales differ ([#1705](https://github.com/DenisSergeevitch/whales2human/pull/1705)). The frozen verdict below is kept as scored.

**What the placebo can tell, 23 December 2026.** Other whales may have heard the *wearer*, so a coda after its start is not free of hearing. In planted worlds where whales only answer each other, this model gives 1.33 (1.12 to 1.57) for the coda not yet heard and a ratio of 1.07 (0.85 to 1.37). A ratio near 1 therefore does not separate answers in both directions from co-timing. Starts within 0.15 s do, and there answering alone [is rejected on these tags, though not confirmed in other years](../failed/answering-alone.md) ([#2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)). The frozen verdict is unchanged.

**In short.** On S19A the heard onset beat the placebo (HR ratio 1.57, 1.12–2.19), but an unheard
onset still carried most of the association. On May 2018 the frozen comparison was
**inconclusive** (1.76, 0.82–3.69). The post hoc S19A story (symmetric bunching within 0.5 s plus
a shortage 0.5–1 s after the start) did **not** transfer. The only pattern seen in both
collections is an excess of other onsets 0.2–1 s **before** the wearer starts. That is what a
heard reaction with some latency would produce, but on May it is descriptive, not a tested
prediction.

## Result on S19A (2014–2016)

**Frozen verdict: directional**, with two qualifications.

| Onset window | Wearer starts O | Expected at equal own time E_own | O/E_own | Hazard ratio (one model) |
| --- | ---: | ---: | ---: | ---: |
| Heard: (t − 1, t] | 262 | 135.90 | 1.93 | 2.99 |
| Not yet heard: (t, t + 1] | 272 | 201.12 | 1.35 | 1.91 |

HR_lag / HR_lead = **1.57**, date jackknife 95% interval **1.12–2.19**. Lag favoured on
**10 of 12** scored dates. The counterexamples are 24 April 2014 (0 of 23 starts after a heard
onset, 5 after an unheard one) and 31 March 2015 (1.32 vs 1.75).

- **Most of the association does not need hearing.** An unheard onset still gives HR 1.91,
  about 59% of the cue's log hazard ratio.
- **Within half a second the two directions are equal** (post hoc D1): 1.04 (0.80–1.34). The
  asymmetry comes from a shortage of other onsets 0.5–1 s *after* the wearer starts.
- **D2 did not support masking by the wearer's own coda, but cannot rule it out** (post hoc,
  corrected after review). The shortage looked deeper after codas that ended within 0.5 s
  (10 / 14.27 = 0.70, 162 starts) than after codas still running past 1 s (57 / 54.01 = 1.06,
  511 starts). Ten starts are too few: a simple Poisson interval for 0.70 is about 0.34–1.29.
  An audio check by @abarsegov on part of sw061b found that late pulses are also recovered less
  often after long codas (see [Limits](#limits)). *Earlier wording: "The shortage is not masking
  by the wearer's own coda."*

## Result on May 2018 (S04, scored once)

Reproduction gate passed: 258 intervals, 248 starts, O 53, E_own 28.14, the #737 holdout counts.

| Onset window | O / E_own | Hazard ratio (one model) |
| --- | ---: | ---: |
| Heard: (t − 1, t] | 53 / 28.14 | 2.16 |
| Not yet heard: (t, t + 1] | 41 / 34.12 | 1.23 |

- **Frozen verdict: inconclusive.** HR_lag/HR_lead **1.76**, cluster bootstrap 95% **0.82–3.69**.
  The lag led on both dates fitted alone: 1.67 on 20 May (143 starts) and 2.23 on 23 May (105).
- **P1, symmetric within ±0.5 s: holds, but uninformatively.** The ratio was 1.34 (0.56–3.27). The
  interval contains 1 only because it is wide.
- **P2, a shortage 0.5–1 s after the start: fails.** The ratio was 19 / 16.93 = **1.12** (0.65–1.54).
- The shared-click screen removed no cue row on these tags. D2 had too few cases (E_own 2.41 and
  9.02) to read.

**Duplicate-screen sensitivity (added after scoring).** Here we followed #737 and left the
overlapping sw140b clips 19, 21 and 26 out entirely. [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516)
instead reads them for the cross-view duplicate screen only, after review. That screen flags
41 rows instead of 2 and leaves 244 intervals and 234 starts (`--views`). Results:

- #737's heard cue: 51 / 27.54, HR 2.07.
- Lag/lead: 2.12 vs 1.18, ratio **1.79 (0.86–4.15)**, still inconclusive.
- P1: 1.35 (0.58–3.77). P2: 1.10, still fails.
- Profile from −1 s to +1 s: 2.22, 2.07, 0.90 | 1.22, 1.16, 1.10.

No conclusion changes.

## Lag profile in both collections

| Onset relative to the wearer's start t | S19A O/E_own | May 2018 O/E_own |
| --- | ---: | ---: |
| 1.0–0.5 s before | 106 / 56.36 = 1.88 | 27 / 12.47 = **2.17** |
| 0.5–0.2 s before | 81 / 44.66 = 1.81 | 19 / 8.80 = **2.16** |
| 0.2–0 s before | 82 / 38.47 = 2.13 | 7 / 6.88 = 1.02 |
| 0–0.2 s after | 82 / 40.12 = 2.04 | 7 / 6.18 = 1.13 |
| 0.2–0.5 s after | 117 / 66.05 = 1.77 | 15 / 11.18 = 1.34 |
| 0.5–1.0 s after | 78 / 100.21 = 0.78 | 19 / 16.93 = 1.12 |

On S19A the excess straddles zero. On May there is none near zero: #737 already reported the
0–0.2 s bin. The excess sits 0.2–1 s *before* the start. The S19A near-zero peak may be specific
to that annotation, for example near-coincident starts split across roles. The 0.2–1 s
before-start excess appears in both collections.

## Earlier work on the same question

[#740](https://github.com/DenisSergeevitch/whales2human/pull/740) (@weals-theater, open)
already compared other-voice starts 0.2–1 s before and after wearer starts on S19A, using
held-out log gain. The earlier window led on 11 of 12 dates. The lead reversed on 812 starts
when comparison moments near other wearer starts were isolated. We missed #740 when planning
([correction](../../experiments/lead-placebo-plan.md#correction-prior-work-missed-added-after-scoring)).
Our S19A 0.2–1 s hazard ratio (1.73, below) agrees with its first result.

## Audit with the repository's data and acoustic checklists (post hoc, 2026-12-22)

[Planned before running](../../experiments/lead-placebo-plan.md#audit-addendum-2026-12-22-written-before-running-it-post-hoc-exploratory);
`experiments/lead_placebo_audit.py`. No frozen verdict changes.

- **A1, the same whale on several dates.** S19A's `Focal` = 1 `IDN` shows some whales carrying
  tags on more than one date: FORK on sw078a, sw085a and sw090b; TBB on sw091a, sw097a and
  sw119b; SOPH, LAIUS and JOCASTA on two tags each. Grouping by wearer (15 groups) instead of date
  (14 groups) gives HR_lag/HR_lead 1.57 with a jackknife interval of **1.06–2.31** (date: 1.12–2.19).
  - Leaving out one wearer gives 1.38 (ATWOOD, sw061b, 378 starts) to 1.81 (FORK, 237 starts).
  - Every other wearer gives 1.50–1.60.
- **A2, second annotations of the wearer's own codas.** Other-voice onsets split by pulse
  interval, as in #737: 862 rows within 0.1 ms of the wearer's and 1,491 unlike or unknown.
  - The near-zero excess appears in both classes: wearer-like 2.11 and 2.57 in the 0.2 s on
    either side of t, unlike 2.15 and 1.67.
  - So the near-coincident peak is not only same-tag copies.
  - The 0.5–1 s post-start shortage is 0.77 in both classes.
  - The heard onset beats the unheard one in both: 2.24 vs 1.50 wearer-like, 1.77 vs 1.24 unlike.
- **A3, clock extremes.** Shifting every other-voice onset by ±2, ±10 and ±50 ms changes a cue
  indicator for 1–4, 8–9 and 32–40 of 959 starts.
  - Heard O/E_own stays at 1.82–1.93 and unheard at 1.33–1.44.
  - Annotation timing at this scale cannot produce the asymmetry.

## S19A sensitivity

| Change | HR_lag / HR_lead (95%) |
| --- | ---: |
| Primary | 1.57 (1.12–2.19) |
| Both windows 0.2–1 s from t | 1.73 (1.18–2.54) |
| Shared-click screen (#737); *later:* 1.40 with as many codas left out that share no click, 1.51 with the shared clicks deleted ([T-2538](double-marks.md)) | 1.38 (1.04–1.85) |
| Without the dominant tag sw061b (378 of 959 starts) | 1.38 (**0.94**–2.01) |
| D1, both windows within 0.5 s (post hoc) | 1.04 (0.80–1.34) |

## What this means for #737

The #737 association reproduces exactly on both collections. On S19A, much of it is bunching
that does not need hearing. That bunching did not transfer to May 2018, and neither did the S19A
shortage after the start. So the S19A argument for "co-timing only" is not confirmed either. What
survives in both collections is a pattern, not yet a tested prediction: the wearer starts more
often 0.2–1 s after another whale's onset has reached it. It also starts more often in the
second before an onset it has not heard: 272 starts against 201.12 expected on S19A (HR 1.91).
On May that HR is 1.23, too imprecise to show either an excess or its absence. The May sample is
too small to separate the two directions (bootstrap interval 0.82–3.69). *Corrected after
review; earlier wording: "It does not start more often just before an onset it has not heard."*

## Limits

- **Exploratory, reused recordings.** S19A and S04 have both been used by #737 and many earlier
  tests. On S19A, D1 and D2 were chosen after seeing the profile. On May, only the verdict, P1
  and P2 were advance predictions.
- Other voices are annotated rows on the wearer's tag, not identified whales. Annotation
  completeness near wearer codas is only partly checked against audio, by @abarsegov in the
  #865 discussion, with the #908 detector. On the S07-covered part of sw061b, inserted late
  pulses were recovered less often after long wearer codas too (65.46% vs 90.37% earlier). The
  short-coda bound (0.620–0.980) allows a 30% loss, so D2 cannot separate masking from other
  causes. On May, recovery 225–975 ms *before* a return barely changed against comparison times
  (−1.24 and −0.49 points), but *after* it fell by 15.33 and 11.70 points. A detector can
  therefore skew a lag–lead comparison by losing later pulses. The same check found that this
  does not explain the earlier-onset excess. No hazard correction follows from it.
  ([late-window bounds](https://github.com/abarsegov/whales2human/blob/17d945c287c2fafe4716bf190def67a4c7fbf18f/experiments/sw061b-visibility-results.md#the-late-comparison-has-different-limits),
  [May comparison](https://github.com/abarsegov/whales2human/blob/9270e58332482ba8dfcc4d9a22b47e6c71899226/experiments/may-risk-audio-results.md))
- **Independence and attachment.** May 2018 gives separate dates and encounters from 2014–2016,
  with another annotation team ([overlap table](../../SOURCES.md#which-recordings-overlap)). It
  is the same Dominica population, so individuals and units may recur. The May plan's "other
  whales" is not established. The wearer is whoever the source teams labelled `Focal` = 1. In
  S19A these are high-amplitude codas on the tag; the S04 wearer marks were audio-checked in
  #404. We did not check tag attachment over each interval separately (no release or slippage
  screen). A start credited to the wearer after a slip would be a misassigned voice.
- An onset's arrival on the tag is arrival at the wearer. The other whale may still have
  given earlier cues (echolocation clicks, movement) that the annotation does not contain.
- The unit is a wearer silence interval. sw061b supplies 39% of S19A starts, and sw140b 44% of
  May starts. The cluster bootstrap treats risk-set terms as fixed.

## Next decisive test

Both public collections are now spent for this question. On a new annotated tag collection,
freeze one comparison: onsets in (t − 1, t − 0.2] against (t, t + 1] in the same model. Predict
a ratio above 1 with a lower bound above 1, and check the before-start onsets against audio.
If it holds, a heard onset predicts the wearer's start beyond co-timing. If the two windows
match, the #737 effect is co-timing.

## Reproduce

[Commands and expected output](../../experiments/README.md#t-865-lead-placebo-for-wearer-joining) ·
[Sources](../../SOURCES.md#s19a-retagged-deployment) · [Log](../../LOG.md) ·
[Rules](../../AGENTS.md)
