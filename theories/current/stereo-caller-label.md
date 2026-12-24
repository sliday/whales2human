# Can the tag's two hydrophones tell whether a coda pair came from two whales?

[T-914] · [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) · @egbred · 2026-12-21 · reanalysis of reused recordings · exploratory

**Yes for codas that overlap in time, on the only stereo tag audio
joined to the timing tables. For separate codas a second or more apart
it is less certain, because one whale's delay can drift.** On that
subset, **at most 6 of the 37 #737 key events could be one source, and
same-whale drift could add about 2, against an excess of about 22**
(frozen verdict: survives; a randomly shuffled label also passes that
rule in 198 of 199 shuffles, so the verdict rests on the class counts,
not on p). #548, #465 and #516/#738 do not have enough stereo coverage
to test.

*Later (2026-12-24):* [T-2524](second-voice.md) ([#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)) uses this label, unchanged,
on overlapping pairs that *sound* like one whale: 19 of 22 have two directions.

- **The label.** A sound reaches the two tag hydrophones with a delay
  set by its direction. Within about a second, two codas whose delays
  differ clearly cannot be one whale. Over seconds, one whale's delay
  can drift or jump as the tag moves. The label uses no loudness, no
  `Focal` flag and no table pulse interval, but it does use the
  annotated click times.
  - Our [tag audio audit (#748, merged 2026-12-22)](https://github.com/DenisSergeevitch/whales2human/pull/748)
    found that the table's caller labels track loudness, so agreement
    with them cannot validate identity. Its stereo rule, one
    absolute-lag threshold against the focal flag, was uninformative
    (balanced accuracy 0.615). The wearer's absolute delay moves between
    chunks (here from about −17 to +11 µs), so this label compares two
    codas close in time instead.
- **Where it works.** It applies to the 218 S07 120 kHz stereo clips,
  which are S19A lines 2–219 on sw061b (2 March 2015, about two hours).
  - Within one coda, click delays agree to a median 0.26 µs (MAD). That
    is one step of M1's 1/32-sample lag grid; M2, which interpolates,
    gives a per-click SD of 0.23 µs. Split halves of one coda differ by
    0.59 µs at the 95th percentile.
  - Whole-coda delays differ more between the two estimators: |M1 − M2|
    has a 95th percentile of 1.18 µs and a maximum of 2.93 µs, and a key
    pair's |Δ| moves by up to 3.0 µs (2.3 µs for #737).
  - Annotated trains that overlap in time come from different whales if
    the annotation is right. Their delays differ by a median 13.2 µs.
    53 of 54 exceed the same-coda 95th percentile (AUC 0.986) and 48 of
    54 exceed the 4 µs two-source cut. 46 of these 54 pairs are
    themselves key pairs (32 of #737's, 14 of #548's), and all 6 at or
    below 4 µs are key pairs. The separation check and the key-pair
    audit are largely the same observation, not an independent
    calibration.
  - Codas of whales of clearly different size (audio pulse intervals
    ≥ 0.4 ms apart, within 10 s, not key pairs) differ by more than 4 µs
    in 60 of 83 pairs (72 %). The label's sensitivity to distinct whales
    is therefore about 70 %, not the 98 % (53/54) the overlapping trains
    suggest.
- **#737 on this subset.** #737 found that the wearer starts in the
  second after another voice's first click.
  - Of the 36 measurable key pairs, **31 are two sources**, 3 have the
    same direction and 2 are unresolved. Control pairs 1–10 s apart are
    two sources in 107 of 119 cases (Fisher p 0.55).
  - **35 of the 37 key pairs overlap in time**: the wearer starts while
    the other coda is still running (in 33 of the 34 measured ones, on
    clicks consistent with each row's direction). Timing alone already
    excludes one whale's consecutive codas for these. What the label
    rules out is one coda annotated twice, an echo, or one train split
    across rows: 29 of the 34 measured overlapping pairs come from
    clearly different directions, including all 13 measured pairs that
    start within 0.2 s, the bin #737 flagged as possible double
    annotation. Both non-overlapping key pairs are two sources (9.2 and
    11.5 µs).
  - The raw rotation excess is 37 observed against 15.25 expected
    (2.43×). Counting only two-source pairs, it is 31 against 11.83
    (**2.62×**), so the retained share is ρ 1.14. The rotation p (0.001)
    is that of the timing excess, which the label leaves in place, not a
    test of the label.
  - Leaving out each recording chunk gives ρ 1.04–1.33.
- **#548 is an evidence gap.** Only 18 of its key pairs lie in the stereo
  block (20 needed). Descriptively, 14 are two sources, 2 same direction
  and 2 unresolved. Four do not overlap in time (all in `_513`), and 3
  of those are same direction or unresolved. In 2 of the 14 two-source
  pairs (42→43, 140→141) the joiner's first click has the wearer's
  direction (see [What this does not show](#what-this-does-not-show)).
  The subset barely shows #548's excess anyway (18 against 14.26
  expected, p 0.21).
- **#465 (6 key starts) and #516/#738 (S04 is mono) cannot be tested.**

[Follow-up on waveform-linked late arrivals](../../experiments/stereo-path-veto/README.md) could not calibrate the registered waveform links on this same encounter. A [post hoc sensitivity](../../experiments/stereo-path-veto/README.md#wrong-donor-margin-sensitivity) showed higher recovery after removing the gate that attributes a late pulse to its own early click.

## Why this question

Several listener-like timing results rest on the tables' caller roles.
If one whale's coda were annotated as two voices, it would create
"another voice starts within a second" events. Three PRs flag this rival:

- [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
  names "wearer codas labelled as another voice" as not excluded, and
  its excess sits in codas with the wearer's pulse interval.
- [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
  names split or misassigned overlapping trains, and has an excess within
  0.2 s of onset.
- [#465](https://github.com/DenisSergeevitch/whales2human/pull/465)'s
  residual disappears without pulse-interval-near cues.

Pulse intervals cannot settle this for similar-sized whales, and levels
are what the labels already encode. Direction of arrival is a third,
physical cue.

## Method

[Frozen plan](../../experiments/stereo-caller-label-plan.md). It was
committed before scoring, after a feasibility stage that it discloses
(see "Already seen" below). Script: [stereo_caller_label.py](../../experiments/stereo_caller_label.py).
Separate check: [stereo_caller_label_check.py](../../experiments/stereo_caller_label_check.py).
Post hoc checks added after review: [stereo_caller_label_posthoc.py](../../experiments/stereo_caller_label_posthoc.py).
The frozen plan's `#748` is [#748](https://github.com/DenisSergeevitch/whales2human/pull/748),
and the review it names is our own review of that audit.

- **Data.** [S07](../../SOURCES.md#s07-wham-clips) clips 1204–1422 (no
  1390) are joined in sequence to [S19A](../../SOURCES.md#s19a-retagged-deployment)
  lines 2–219: REC by first appearance, then `Whale`, then line, with
  all 218 lengths matching `Duration` + 1 s within 2 samples. This is the
  join used in #748. It is our inference; the release has no per-file
  metadata.
- **Clicks.**
  - Each annotated click is located as the largest |ch1|+|ch2| sample
    of the 2–45 kHz band within ±2 ms.
  - A click is rejected if another train's click is predicted within
    ±3 ms, if it is clipped, if it is below 10× the clip's median level
    on either channel, or if the channel correlation is below 0.7.
  - Its delay comes from FFT cross-correlation of 1 ms Hann windows,
    interpolated ×32.
  - Of 1,310 clicks, 1,272 are accepted: 16 collisions, 13 clipped,
    1 weak, 8 low correlation. 214 of 218 codas have ≥ 3 accepted clicks.
- **Label.** For two measured codas, Δ = |difference of median delays|:
  - two sources if Δ > 4 µs (about half a sample);
  - same direction if Δ ≤ 2 µs;
  - unresolved in between.
  - "Same direction" does not mean the same whale. One hydrophone pair
    gives one cone angle, and two whales can share it.
- **Rescoring.** On the stereo subset, with my own event definitions:
  - J737 targets are wearer starts after a complete wearer coda (≤ 60 s,
    same 30 s cluster), cued by another voice's first click in the
    preceding second.
  - J548 targets are other-voice starts after the same voice's coda,
    cued by a wearer onset.
  - On all of sw061b these definitions give 137 and 113 key events,
    against 135 published for #737 and 112 published for #548 (both on
    2015-03-02).
  - O counts targets with a cue (table roles), and O_s those whose cue
    is two sources from the target.
  - E comes from 999 within-cluster rotations of the cue-role codas,
    each carrying its own delay.
- **This is not the published hazard model.** There is no own-cycle
  baseline. It only asks whether the raw excess needs pairs that could
  be one whale.

## Results

| | Key pairs in stereo | Two / same / unresolved / unmeasured | Control pairs (1–10 s), two-source | Table O / E (R) | Two-source O / E (R) | ρ | Frozen verdict |
| --- | ---: | --- | ---: | --- | --- | ---: | --- |
| J737 (#737) | 37 | 31 / 3 / 2 / 1 | 107 / 119 | 37 / 15.25 (2.43, p 0.001) | 31 / 11.83 (2.62, p 0.001) | 1.14 | survives (a shuffled label passes in 198/199) |
| J548 (#548) | 18 | 14 / 2 / 2 / 0 | 81 / 106 | 18 / 14.26 (1.26, p 0.21) | 14 / 11.28 (1.24, p 0.25) | 0.92 | evidence gap (< 20) |
| #465 | 6 | not scored | | | | | evidence gap |
| #516 / #738 | 0 | S04 is mono 60 kHz; per the plan's feasibility count, the sw140a/b overlap (two tags recording together on 20 May 2018) holds ≤ 2 such starts | | | | | evidence gap |

**What the verdict carries.** Under the scorer's own delay shuffle, a
random label passes the frozen rule in 198 of 199 shuffles (p_s ≤ 0.05
in all of them; the observed R_s is above 89 % of them). "Survives"
therefore shows only that no deficit was found. The informative result
is the class count: even if every same, unresolved or unmeasured pair
were one source, at most 6 of 37 key events are one-source, against an
excess of about 22 (O − E = 21.7).

**Guard (J737).** Leaving out each REC gives ρ from 1.04 to 1.33. The
largest share, `_3872` with 14 key pairs, gives 1.33 when left out. The
verdict stands.

**Reported controls (J737, these do not change the verdict).**
- Two-source cut at 3 µs: R_s 2.47. At 6 µs: 2.70. Counting unresolved
  pairs as two sources: 2.45.
- Permuting coda delays within each REC (an uninformative label) gives
  R_s median 2.44 (5–95 % 1.93–2.83). The first scored run printed 2.41
  (1.93–2.85): it iterated RECs in set order, which changes between
  processes. Fixed after scoring; no other number changed.
  - Most pairs of any kind are two sources, so the relabel removes
    little either way. ρ > 1 means only that key targets are slightly
    more often two-source than random rotated pairings (31/37 = 0.84
    against E_s/E_t = 0.78); it is not a gain.
  - What the test can detect is a deficit of two-source key pairs. There
    is no significant one: 31/36 key against 107/119 control (Fisher
    p 0.55); same direction 3/36 against 5/119 (p 0.39). A shuffled
    label passes the frozen rule in 198 of 199 shuffles.
  - The control pairs almost never overlap in time (2 of 123), while the
    key pairs almost always do, so this comparison is descriptive.
- Two key pairs share two or three clicks within 1 ms (lines 69/70,
  110/111). Their remaining clicks differ by about 14 µs, so they are two
  whales with coincident clicks, not one coda annotated twice. #737's own
  shared-click screen dropped 154 rows (HR 1.99); the stereo label
  complements it for pairs that share no click.
- No key pair is a constant-offset copy (echo).
- Post hoc, after review: widening the collision screen from ±3 to
  ±10 ms, which covers the wearer's later pulses, gives 29 two / 3 same
  / 2 unresolved / 3 unmeasured for #737 and 12 / 2 / 2 / 2 for #548.
  Two pairs of each become unmeasured; the other counts are unchanged.
- Post hoc, after review: 9 of 214 codas have widely spread click
  delays (M1 MAD > 2 µs). They touch 3 #737 key pairs (13→14, 136→137,
  193→194) and 3 of #548's (39→40, 73→74, 114→115). Line 13's four clicks
  are bimodal (+2.9, +1.8, −22.9, −24.0 µs). With those codas
  unmeasured, #737 keeps 28 two-source key pairs: 28 against 11.05
  expected (2.54×, ρ 1.08).

**Second implementation.** The check script uses its own parser and
join, a different delay estimator (resampling ×8, no taper) and the
rotation null evaluated exactly on a 5 ms grid with convolution.
- It reproduces O 37 / 31 and 18 / 14 exactly. E is 15.30 / 12.06
  (J737) and 14.35 / 11.38 (J548), within 2 %. The exact p_upper is
  0.0001 for J737 and 0.21 / 0.27 for J548.
- The class counts are identical. Two J737 pairs swap between same and
  unresolved (lines 101/102 and 186/187, near the 2 µs line). No pair
  crosses the 4 µs two-source line.

**Same-direction key pairs** (candidates for one whale, or two whales on
one cone):
- J737: 107→108 (0.13 µs), 120→121 (1.82), 186→187 (1.30); unresolved
  101→102 and 103→104 (2.3). These memberships are estimator-dependent
  (see [What this does not show](#what-this-does-not-show)).
- J548: 73→74, 75→76; unresolved 79→80 (2.6 µs), the pair #552 found
  equal at integer resolution, and 81→82.
- Same direction is not the same whale. In 186→187 the audio pulse
  intervals are 2.0 and 3.08 ms, so these are two whales of different
  size on one cone.

## Post hoc: which coda of a pair is the wearer?

The relational label cannot say which coda of a two-source pair is the
wearer. Anchored on the annotators' majority (the median delay of other
wearer-labelled codas within ±60 s, within 3 µs):
- J737: 28/37 key targets sit on that track, against 43/64 other wearer
  targets and 4/36 key cues.
- J548: 4/18 joiners sit on the wearer track, against 7/73 other
  other-voice targets, and 12/18 cues.

This uses table roles, so it is description only. The J737 targets look
no less wearer-like than other wearer starts. The J548 joiners on the
wearer track (4) are the cases to inspect first.

## Post hoc: could one whale look like two sources?

Added after review (`--same-source` and `--estimators` in the post hoc
script). These numbers do not change the frozen verdict.

- **Within one coda** (≥ 6 accepted clicks, n 50), first versus second
  half (median 0.43 s apart): 0 of 50 above 4 µs, 95th percentile
  1.73 µs. First 3 versus last 3 clicks (median 1.06 s apart): 0 of 50
  above 4 µs, 95th percentile 2.60 µs.
- **Consecutive codas of one annotated source**, not overlapping:
  - wearer-labelled: none less than 1 s apart; 4 of 76 above 4 µs at
    1–5 s gaps;
  - other voices with the same `Whale` number: 15 of 67 above 4 µs at
    2–5 s gaps, an upper bound that includes mislabels.
- **One source without labels**: loud codas (≥ −15 dBFS) with the tag's
  dominant audio pulse interval (3.02–3.14 ms) that do not overlap.
  Consecutive codas 2–5 s apart differ by more than 4 µs in 3 of 54
  cases (6 %; 3 of 29 at 5–10 s; 6 of 55 at 2–5 s with the independent
  estimator below). If all 36 measurable #737 key pairs were one whale,
  about 2–4 would be called two sources, not 31.
- **Consequence.** Drift between codas can matter only for the 2
  non-overlapping #737 key pairs, which are at 9.2 and 11.5 µs. For the
  35 overlapping ones the one-source case is one train split across
  rows, and within one train the delay did not move by 4 µs in this
  sample.

## What this does not show

- **One date, one tag, two hours.** The subset holds 37 of #737's 262 cue
  events and 18 of #548's 275. It says nothing about the other 13 dates
  or May 2018.
- **Not the hazard models.** The rotation O/E ignores the own-cycle
  baseline that #548 and #737 fit. It tests the label, not the full claims.
- **Already seen.** Before the plan, the feasibility stage listed every
  key target and its cue by S19A line, and printed the delay differences
  of the 54 overlapping pairs. These include 32 of the 37 #737 key pairs
  (2 more were flagged as double annotations), among them all 5 same or
  unresolved pairs, and 14 of #548's 18. The 2 and 4 µs cut-offs were
  fixed after that. The key-pair classes were therefore effectively
  known at the freeze; only the expected counts, ρ and p were computed
  after it. The result is **exploratory**.
- **"Two sources" excludes one whale, not a misassigned wearer.** A pair
  can be two whales neither of which is the wearer. The wearer track
  above only describes this.
- **The click that times the event.** "Two sources" compares coda
  medians. It does not check the click that times the event. In 2 of
  #548's 18 key pairs (42→43, 140→141) the joiner's first click has the
  wearer's direction and sits 3.10 and 9.42 ms after a wearer click
  (about 1× and 3× the wearer's 3.08 ms pulse interval), so it is
  probably a wearer pulse annotated as another voice. The label still
  calls both pairs two sources. A third joiner's first click (39→40)
  fits neither row. No #737 cue onset has the target's direction. The
  ±3 ms collision screen is narrower than the wearer's multi-pulse span;
  the ±10 ms sensitivity is under Results.
- **Per-pair classes near the thresholds depend on the estimator.** The
  inter-channel delay of a coda is not a pure direction delay: between
  17–24 kHz and 3–10 kHz it differs by more than 4 µs in 19 of 108 loud
  codas (noise of that difference: 0.78 µs at the 95th percentile),
  consistent with a reflection or the tag body inside the window. An
  independent band-limited GCC-PHAT estimator also finds 31 two-source
  #737 key pairs, but seven pairs change class (for example 13→14:
  4.3 → 0.0 µs; 191→192: 9.1 → 1.5 µs; 101→102: 2.3 → 10.4 µs). The
  result does not depend on this: counting only pairs that are two
  sources under six estimators gives 22 against 8.39 expected (2.62×,
  ρ 1.14).
- **Wearer anchor.** The published sperm-whale procedure ([Oliveira et
  al. 2016](https://doi.org/10.1121/1.4949478)) anchors the wearer on its
  own echolocation clicks near the coda. The coda crops do not contain
  them, so this page uses the relational label instead.
  - The wearer-labelled delays jump between chunks, and once by about
    12 µs within 3 s (lines 179→180, with a 5 dB level rise at an
    unchanged audio pulse interval, which fits a tag or posture change
    on one whale). One source without labels crosses 4 µs in 6 % of
    consecutive codas 2–5 s apart (see the post hoc section above).
- **Hydrophone spacing unverified.** No published spacing was found for
  the DSWP DTAG-3. DTAG-2 used 2.5 cm ([Shaffer et al. 2013](https://doi.org/10.1121/1.4776177), who write "DTag" without a version).
  Coda delays measured on at least 5 clicks span −28.5 to +12.8 µs
  (41.3 µs). A constant channel offset shifts this range but cannot
  widen it, so either the spacing is at least about 3.1 cm (3.05–3.18 cm
  for sound speeds of 1480–1540 m/s), wider than the DTAG-2's 2.5 cm, or
  part of the measured delay is not direction (see the frequency
  dependence above). Only differences are used here.

## Next test

- **First, by waveform:** #548's 42→43 and 140→141, where the joiner's
  first click looks like a wearer pulse.
- Then the other J548 joiners that sit on the wearer track, and the
  same-direction pairs listed above.
- Score #548 and #737 with this label on longer continuous stereo tag
  audio, which the DSWP or CETI may hold. That audio would also contain
  the wearer's usual clicks to anchor its direction, as in Oliveira et al.
- In that plan, freeze a frequency-resolved delay (or a short window
  that excludes surface echoes) and a within-coda dispersion gate, and
  validate on pairs of different audio pulse interval rather than on
  overlapping annotated trains.

## Credit

- **Data.** S07: Paradise et al. (WhAM, DSWP recordings, CC BY 4.0).
  S19A: Assayag, Gero, Paradise and Diamant (2026).
- **Effects.** #548, #737, #465 and #516 by @Takexito; #738 by @lemonleks.
- **Earlier stereo checks.** @abarsegov (#465 comments), @weals-theater
  (#552) and @Waland2 (#787). The clip join is from #748 and its review.
- **Method.** The angle-of-arrival approach follows Johnson et al.
  (2006), as described by Shaffer et al. (2013) and Oliveira et al. (2016).
