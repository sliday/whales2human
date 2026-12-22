# Thirty checks: what one whale's sound predicts about another's next move

@lazarevtill with Claude Code (Claude Opus 5.5) · 2026-12-22 · plans frozen before any score

## Why thirty

The [next-click test](../theories/failed/next-click.md) found nothing at the scale of single
clicks. A response might sit elsewhere: in feeding buzzes, in the start or end of a dive,
in codas heard during foraging, or in movement. We wrote thirty small tests in five
themes and fixed each rule before scoring it. Each plan was written by a separate agent.
A further agent checked all of them against the earlier work here.

| Theme | Predictor | Outcome |
| --- | --- | --- |
| A | Echolocation events of the partner, on paired tags | The other whale's next event |
| B | Codas credited to another whale on a tag | The wearer's own clicking |
| C | Codas heard by the wearer | Its next dive decision |
| D | The partner's movement, or sound with movement | The listener's movement |
| E | Timing, source checks and counterexamples | |

## Data and what we have seen

All dates were used here before. Click times and listed depths:
[S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Codas:
[S19A](../SOURCES.md#s19a-retagged-deployment). Movement:
[S06](../SOURCES.md#s06-depth-and-posture). We know the next-click scores, the heard-call
and stillness scores, and the clock faults found in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
The agents that wrote the plans looked only at the structure of the files and at counts
of eligible events. None computed a relation between a predictor and an outcome. Each
plan says what its author looked at.

[thirty/common.py](thirty/common.py) reads the three sources the same way for every
test. It puts codas on the click clock, takes 11.23 s off the clicks of 091a after
6,432 s for joins with movement, and gives the clocks between tags from shared clicks.

## Rules for every test

- **One primary score**, one-sided, in the direction stated before scoring.
- **A null of at least 999 draws** that keeps the relevant structure: wrong clocks 2 to
  20 minutes off for tests across tags, shifts within a recording or matched moments for
  tests on one tag. The smallest possible *p* is then .001.
- **Dates weigh equally.** Several tags of one date are one encounter.
- **Before the score**, the code is run on the null only, with an effect planted, to
  show what the test can see. The code and that calibration are committed and pushed.
  Only then is the score computed, once.
- **Clocks.** No click-level join of 078c or 078d with 078a or 078b across the step at
  16,346 s on 078c, and none of 078d with 078a or 078b. Thirty seconds around both
  skips are left out. Shared clicks are left out with 30 s on either side.
- **Coverage.** Where codas are counted, only stretches with coda annotation count.
  A missing mark is not silence.

## Decision across the thirty

With thirty tests, some will pass by chance. A test **holds** only if all of these are true:

1. Its *p* survives the Holm correction over all thirty at .05 (the smallest *p* must
   then be at most .0017).
2. Leaving out any one date, *p* is at most .05.
3. The effect points the stated way on more than half the dates that have eligible units.

A test **fails** if its *p* exceeds .05 or its own failure condition is met. It
**abstains** if it has fewer eligible units than its plan requires. Everything else is
**not shown**. Since all dates were used before, a test that holds is an exploratory
finding. Only new encounters can confirm it. No test here can show hearing, intent or
meaning.

## Before scoring

Written on 2026-12-22 after the code and its calibration, before any score. One agent per
three tests wrote the code. One agent per theme then read it against the plans and fixed
bugs. The worst: A3's check for doubled clicks counted the wrong events, so A3 could never
have passed. A date with no events at the true clock could give A1 and A3 the smallest *p*.
In D1, D2 and D6 one missing pitch value spoiled every later mean. Our shared *p* counted
missing null draws, which made *p* too small. All 30 self-tests pass. The calibrations are in
[thirty/calibration](thirty/calibration/). They use wrong clocks or shifted moments only.

**Rules settled now, for all thirty.**

- A date **points the stated way** when its own one-sided *p* is at most .5, that is when
  its value lies beyond the middle of its own null. Several nulls are not centred on zero,
  so the sign of the raw value would mislead. Only dates with eligible units count.
- A *p* from fewer than 999 usable null draws stands, with its smallest possible value
  stated. This affects B4, C2, C3, C6, D1 and D6.
- **E1, E4 and E5 ask whether the sources are sound.** Their *p* measures evidence for a
  fault or a clock. They keep their own outcome classes and still count in the Holm
  correction, which only makes the other tests harder to pass.
- E6 needs clocks from E2 and E4. It is calibrated again with their output and scored after them.

**What each test can show**, from its calibration. A non-pass of an underpowered test says
nothing. Such a test cannot fail, only abstain or remain not shown.

| Test | Calibration | Reading of a non-pass |
| --- | --- | --- |
| A1, A2 | A 10-point rise passes in 95% and 100% of tries. Two dates qualify | Fails |
| A3 | A 5-point rise is seen in 28% of tries | Not shown |
| A4 | No wrong clock reaches the required five dates and 25 events | Abstains |
| A5 | 80% power, the bar exactly. The test abstains at 23% of wrong clocks | Fails |
| A6 | All eight dates qualify. The required control has 72% power | Fails |
| B1 | Planted effect seen. Cues had already slowed before the coda (SMD −0.59) | Fails, with that caveat |
| B2, B3 | Power .07 and .02. About 6% of matched moments start clicking within 30 s | Not shown |
| B4 | Smallest reachable *p* is .27 | Cannot hold |
| B5 | Three matched onsets on three dates, plan needs eight on four | Abstains |
| B6 | Power .72 at .05, .15 at the Holm level | Fails |
| C1 | Null has 21 distinct values, *p* is about .0008 or at least .058 | Fails |
| C2 | Power .59. 809 of 1,202 shifts usable | Fails |
| C3 | Smallest reachable *p* about .0066 | Cannot hold |
| C4 | Power 100% at .05 | Fails |
| C5 | The outcome never occurs in the null, which has no spread. While debugging, the builder saw that it is 0 on all lingering samples of 078a, 085a and 090a. **Partly unblinded and uninformative** | Uninformative |
| C6 | Power 100%. Null centred at .74, so most dates point the stated way by default | Fails |
| D1 | Power .17. False alarms 26% among clocks with a verdict | Uninformative |
| D2 | Power 0. The plan's minimum of three events a date gave no null at all, so one event a date is used | Abstains or uninformative |
| D3 | Power .43 | Not shown |
| D4, D5 | All 2,162 wrong clocks give a verdict. False alarms 8% for D4 | Fails |
| D6 | Power .16 | Uninformative |
| E1 | A planted clock step is found in 1% of tries, and the known step on 091a would be missed | Uninformative |
| E2, E3, E4 | Planted shared stretches and copies are found in 93% or more of tries | By plan |
| E5 | The stand-in pair recovers its planted pauses exactly | By plan |
| E6 | Calibrated on stand-ins only. Rerun with E2 and E4 clocks before its score | By plan |

So 12 of the 30 can fail as planned and five are working source checks. The other 13
cannot show anything on these data, whatever their score. We score them anyway and report them.

## The tests

Written before any score. Each entry states the sound, caller, recipient, behaviour,
time and horizon, unit, expected direction, strongest rival, eligibility, abstention,
score, null, failure condition, sensitivity check, and what its author had seen.

| ID | Test | Recipient behaviour | Expected |
| --- | --- | --- | --- |
| [A1](thirty/plans.md#a1--a-companions-buzz-start-and-the-listeners-own-next-buzz-start-3-to-30-s-later) | A companion's buzz start and the listener's own next buzz start, 3 to 30 s later | Listener buzz start (first click of a C6 buzz). Y = 1 if any listener buzz starts in (t+3, t+30], otherwise 0. The span (t, t+3] is a dead zone against duplicate listings… | One-sided upward: T(0) greater than the wrong-clock null. |
| [A2](thirty/plans.md#a2--a-companions-buzz-start-and-a-silent-pause-in-the-listeners-regular-clicking-1-to-10-s-later) | A companion's buzz start and a silent pause in the listener's regular clicking, 1 to 10 s later | Listener silent pause: a raw gap g >= max(3 s, 3 x median of the 5 raw gaps before it). Its first click (the last click before the silence) must lie in (t+1, t+10] and mu… | One-sided upward (listener pauses more than expected). |
| [A3](thirty/plans.md#a3--restarting-together-a-companions-return-to-regular-clicking-and-the-listeners-own-restart-within-4-s) | Restarting together: a companion's return to regular clicking and the listener's own restart within 4 s | Listener resumes regular clicking: Y = 1 if its first U click after t lies in (t, t+4]. | One-sided upward (more restarts than the own-pause hazard predicts). |
| [A4](thirty/plans.md#a4--relay-at-depth-a-companions-first-echolocation-clicks-of-a-dive-and-the-end-of-the-listeners-foraging-bout-within-5-min) | Relay at depth: a companion's first echolocation clicks of a dive and the end of the listener's foraging bout within 5 min | End of the listener's current foraging bout B: its last usual click before a silence of at least 480 s (D3). Y = 1 if end(B) lies in (T+10, T+300]. | One-sided upward: mean (Y - e) higher at the true clock than at wrong clocks. |
| [A5](thirty/plans.md#a5--starting-together-a-companions-first-clicks-of-a-dive-and-a-silent-listeners-own-first-click-within-5-min) | Starting together: a companion's first clicks of a dive and a silent listener's own first click within 5 min | The listener starts clicking: Y = 1 if its next raw click after t lies in (t, t+300]. | One-sided upward. |
| [A6](thirty/plans.md#a6--moving-toward-a-companions-depth-after-it-interrupts-its-search-clicking) | Moving toward a companion's depth after it interrupts its search clicking | Vertical approach to d_p. s = sign(d_p - d_L(t)), v = s x (d_L(t+60) - d_L(t)), v0 = s x (d_L(t) - d_L(t-60)). Event score Y = clip(v - v0, -100, 100) m per min. d_L(x) =… | One-sided upward (the approach speeds up after the event). |
| [B1](thirty/plans.md#b1--heard-coda-during-steady-echolocation-less-clicking-in-the-next-8-s) | Heard coda during steady echolocation: less clicking in the next 8 s | Echolocation output: N = usual clicks u in (s, s+8] against the number expected from the wearer's prior pace, 8/m. A stop, slowing and an unlisted buzz all lower N; buzz … | Less clicking: S1 < 0. |
| [B2](thirty/plans.md#b2--heard-coda-in-the-silent-descent-echolocation-starts-later) | Heard coda in the silent descent: echolocation starts later | Echolocation onset: Y = 1 if the wearer's first usual click after s falls in (s, s+30]. | Delay: S2 < 0 (fewer onsets within 30 s after a heard coda). |
| [B3](thirty/plans.md#b3--hearing-or-calling-is-the-echolocation-delay-larger-after-a-heard-coda-than-after-the-wearers-own-coda) | Hearing or calling: is the echolocation delay larger after a heard coda than after the wearer's own coda? | Echolocation onset within 30 s (Y as in B2), each cue against its own matched moments. | S3 > 0: the heard-coda deficit is more negative than the own-coda deficit. |
| [B4](thirty/plans.md#b4--timing-lock-does-echolocation-start-1-5-s-after-a-heard-coda-ends) | Timing lock: does echolocation start 1-5 s after a heard coda ends? | Echolocation onset o: the first usual click of a dive while descending. | More locking: S4 above its shifted null. |
| [B5](thirty/plans.md#b5--slower-first-echolocation-clicks-after-a-heard-coda) | Slower first echolocation clicks after a heard coda | Initial echolocation pace F = ln(median of the first 10 gaps between u clicks, from the onset click). | Slower start: S5 > 0. A listening-gap hypothesis chosen in advance. |
| [B6](thirty/plans.md#b6--vocal-reply-before-echolocation-the-wearers-own-coda-within-6-s-of-a-heard-coda-in-the-silent-descent) | Vocal reply before echolocation: the wearer's own coda within 6 s of a heard coda in the silent descent | The wearer starts its own coda in (e, e+6]. A vocal outcome: codas are the wearer's own clicking. | More replies than under within-excerpt circular shifts (S6 above null). |
| [C1](thirty/plans.md#c1--heard-codas-during-the-ascent-and-the-length-of-the-next-surface-interval) | Heard codas during the ascent and the length of the next surface interval | Length of the surface interval that follows: L_k = min(3,600, (a(k+1) - s_k)/10) s (CD5). | Longer, one-sided: event better when L_event > L_j (ties 0.5). Hypothesis S > 0.5, fixed before any surface length was related to codas: a whale hearing others call as it… |
| [C2](thirty/plans.md#c2--time-to-reach-the-surface-after-a-heard-coda-during-the-ascent) | Time to reach the surface after a heard coda during the ascent | Surfacing: the first index s after the dive's run end b with zc < 10 m (CD5). | Sooner, one-sided: event better when A_event < A_comparison. Hypothesis S > 0.5. |
| [C3](thirty/plans.md#c3--heard-codas-during-the-descent-and-the-depth-of-that-dive) | Heard codas during the descent and the depth of that dive | Bottom depth of the same dive: Zb = median zc over [bs, ae] (CD5), the layer of the deep part of the dive. | Shallower, one-sided: event better when Zb_event < Zb_j. Hypothesis S > 0.5 (cohesion: a listener stays nearer the calling group). |
| [C4](thirty/plans.md#c4--a-partners-codas-and-the-recipients-next-dive-phase-change-two-tags-wrong-clocks) | A partner's codas and the recipient's next dive-phase change (two tags, wrong clocks) | B's next phase change. Phases (CD5): SI [s_k, a(k+1)); descent [a, bs); bottom [bs, ae]; ascent (ae, s). Outcome: end of the current phase. | Advance, one-sided: event better when R_event < R_comparison. Hypothesis S > 0.5. |
| [C5](thirty/plans.md#c5--go-deep-or-turn-back-after-a-heard-coda-while-lingering-at-10-to-150-m) | Go deep or turn back after a heard coda while lingering at 10 to 150 m | Commit = 1 if zc reaches 300 m within (i, i + 12,000] samples and before any later sample with zc < 10 m; otherwise 0. | Commit, one-sided: event 1 vs comparison 0 scores 1, equal 0.5, event 0 vs comparison 1 scores 0. Hypothesis S > 0.5. |
| [C6](thirty/plans.md#c6--descent-pace-after-a-heard-coda-during-an-active-descent) | Descent pace after a heard coda during an active descent | Depth gained over the next 120 s: G = d0(i + 1200) - d0(i), trailing means at both ends. | Slower, one-sided: event better when G_event < G_comparison. Hypothesis S > 0.5 (cohesion or attention). |
| [D1](thirty/plans.md#d1--departure-following-does-a-listener-at-the-surface-leave-within-100-s-after-its-partner-leaves) | Departure following: does a listener at the surface leave within 100 s after its partner leaves? | The listener's departure D_L ending its current closed surface interval: the last second with 1-Hz depth at or below 5 m before a foraging dive that reaches at least 100 … | One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. |
| [D2](thirty/plans.md#d2--click-onset-does-a-listener-still-at-the-surface-leave-within-100-s-after-its-partner-starts-echolocating-below) | Click onset: does a listener still at the surface leave within 100 s after its partner starts echolocating below? | The listener's departure D_L from its current closed surface interval (D1). | One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. |
| [D3](thirty/plans.md#d3--end-of-foraging-does-a-listener-stop-foraging-within-2-min-after-its-partner-falls-silent-at-depth) | End of foraging: does a listener stop foraging within 2 min after its partner falls silent at depth? | The listener's end of dive: the last usual click of its current foraging bout, followed by at least 480 s of silence. Pressure not used (only S429C for 078d, 140, 215). | One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. |
| [D4](thirty/plans.md#d4--strike-following-at-depth-does-a-listener-make-a-sudden-acceleration-burst-within-30-s-after-its-partner-does) | Strike following at depth: does a listener make a sudden acceleration burst within 30 s after its partner does? | A fresh burst by the listener: a 10-Hz sample k where j(k) = 10 x /A(k+1) - A(k)/ exceeds the listener's own 99.5th percentile of j over its samples with zc >= 300 m, wit… | One-sided upward: mean (hit - e) higher at the true clock than at wrong clocks. |
| [D5](thirty/plans.md#d5--reversal-following-at-depth-does-a-listener-reverse-its-vertical-direction-within-30-s-after-its-partner-does) | Reversal following at depth: does a listener reverse its vertical direction within 30 s after its partner does? | A vertical reversal by the listener, confirmed when it has moved 10 m back from its extreme depth since its last reversal. | One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. |
| [D6](thirty/plans.md#d6--relay-does-a-listener-leave-the-surface-within-3-min-after-its-partner-comes-back-up) | Relay: does a listener leave the surface within 3 min after its partner comes back up? | The listener's departure D_L from its current closed surface interval (D1). | One-sided: mean excess (hit - e) higher at the true clock than at wrong clocks. A relay predicts a positive value. |
| [E1](thirty/plans.md#e1--block-wise-clock-check-of-the-click-file-against-the-motion-sensors-on-24-dominica-tags) | Block-wise clock check of the click file against the motion sensors on 24 Dominica tags | Movement around each pause edge: click_clock.movement() (log /diff(A)/, 1-s running mean at 10 Hz) from 60 s before to 60 s after the edge; used only to place the click c… | Expected: no adjacent pair of blocks differs by 6 s or more (one clock per tag apart from 091a). S tested upward (larger step) against a within-tag permutation null. |
| [E2](thirty/plans.md#e2--shared-clicks-on-same-date-tag-pairs-that-have-no-clock-yet) | Shared clicks on same-date tag pairs that have no clock yet | None (source check). | Expected: at least one candidate two-whale pair has a shared-run cluster larger than every decoy. One-sided upward against decoys. |
| [E3](thirty/plans.md#e3--how-long-is-the-078c-skip-recovering-the-19-march-2015-clocks) | How long is the 078c skip? Recovering the 19 March 2015 clocks | None (source and timing check). | Expected: a significant cluster at L between 8 and 18 s (sensor fits 9-15 s, recount 10-17 s). L > 0 means the click file lost the seconds too. |
| [E4](thirty/plans.md#e4--do-shared-clicks-confirm-the-norway-deployment-clocks-used-by-earlier-tests) | Do shared clicks confirm the Norway deployment clocks used by earlier tests? | None (timing check of a popular clock). | Expected: on every date with a shared-click cluster, the published offset lies within 3 s of the shared-run offsets (0 contradicted dates). |
| [E5](thirty/plans.md#e5--two-tags-on-one-whale-is-a-pause-in-a-click-list-a-pause-by-the-whale) | Two tags on one whale: is a pause in a click list a pause by the whale? | Pausing: a 5-60 s gap in a click list. | Expected F <= 5% (list pauses are real). One-sided test for the counterexample F > 5%. |
| [E6](thirty/plans.md#e6--does-the-listeners-click-lean-toward-one-position-in-the-partners-rhythm-on-new-paired-dates) | Does the listener's click lean toward one position in the partner's rhythm on new paired dates? | The timing (phase) of the recipient's echolocation clicks relative to the partner's rhythm. | Upward: listener clicks gather at one phase more than with near-wrong clocks. |

The full plans, with every threshold, are in [thirty/plans.md](thirty/plans.md).

## Outcome

Added after the score. No test held. The results, the checks that traced the near misses and the corrections found after the score are in [thirty-checks.md](../theories/failed/thirty-checks.md).
