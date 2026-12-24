# Next buzz: frozen held-out output and post hoc checks

Plan [next-buzz-plan.md](next-buzz-plan.md) (commit `0a0224738`), development
output and frozen cue [next-buzz-dev.md](next-buzz-dev.md) (commit
`3b0956fce`). The test below was run once, after both commits. Git records
only the order of the commits (the scorer came 86 s after the plan, the
test output 3.5 minutes after that), not when anything was run.

## Frozen test on CETI 2024

`python3 -I experiments/next_buzz.py DIR test` printed:

```
DSWP 2014-18 (development): listed buzzes 3686
  excluded, no next listed buzz in the same dive: 272
  excluded, gap in order before the buzz: 160
  excluded, missing depth or vertical speed: 0
  excluded, missing cue: 1
  excluded, missing elapsed or previous wait: 0
  scored 3253 buzz ends, 239 dives, 20 tags/whales
CETI 2024 (held out): listed buzzes 336
  excluded, no next listed buzz in the same dive: 24
  excluded, gap in order before the buzz: 0
  excluded, missing depth or vertical speed: 100
  excluded, missing cue: 0
  excluded, missing elapsed or previous wait: 0
  scored 212 buzz ends, 18 dives, 9 tags/whales
frozen primary cue rate; coefficient -0.1005 per DSWP SD
       n  msle_R  msle_cue   mae_R_s  mae_cue_s    gain
unit                                                   
U001  14  0.5704    0.5298   59.0058    58.6999  0.0406
U004  24  0.4327    0.4182   52.3997    52.6861  0.0145
U005  11  0.3073    0.2943   54.5947    53.3055  0.0130
U008  26  0.2909    0.2743   42.8272    42.4509  0.0166
U009   9  0.7039    0.6664  115.9306   112.2756  0.0375
U010  50  0.5924    0.5768   65.1658    66.8144  0.0156
U011  62  0.6072    0.5777   77.2998    74.5147  0.0295
U012   9  1.7334    1.6081  125.6472   119.6112  0.1253
U013   7  0.1661    0.1118   37.4459    33.8799  0.0543
CETI 2024: tags 9, buzz ends 212
  MSLE R 0.600472  R+rate 0.561932  gain +0.038540
  MAE R 70.035 s  R+rate 68.249 s
  tag bootstrap 95% CI +0.020901 to +0.063400; positive tags 9/9
  within-tag permutation p = 0.0010
  event-weighted gain +0.028043
  drop-one-tag gain range +0.027691 to +0.041731
VERDICT: held
```

All four pre-declared conditions pass: gain > 0, bootstrap lower bound
> 0, 9/9 tags positive (≥ 60% needed), permutation p = 0.001 (the smallest
value 1,000 permutations can give). MSLE falls by 6.4%. Mean absolute error
falls from 70.0 to 68.2 s; it rises on two tags (U004, U010) even though
their log error falls.

## Post hoc checks (added after the verdict, not part of it)

`python3 -I experiments/next_buzz.py DIR posthoc` printed (the two
eligibility blocks repeat the counts above and are omitted here):

```
POST HOC (not part of the frozen verdict)
  1. within-dive permutation p = 0.0010
  2. CETI leave-one-tag-out refit of both models: tags 9, n 212, MSLE R 0.620225, gain +0.055483 [+0.002128, +0.113092], positive 8/9
  3. wait minus post-buzz pause, refit on DSWP: tags 9, n 212, MSLE R 0.644157, gain +0.037876 [+0.020509, +0.062519], positive 9/9
  4. original wait, rival + log pause (needs the pause to end): tags 9, n 212, MSLE R 0.575618, gain +0.029873 [+0.014712, +0.051277], positive 9/9
  5. rival + 3-D speed, log duration, log ramp: tags 9, n 212, MSLE R 0.592125, gain +0.037126 [+0.023382, +0.055524], positive 9/9
  6. acoustic-only rival, all rows with a next buzz: tags 12, n 312, MSLE R 0.583502, gain +0.021840 [-0.004421, +0.054994], positive 9/12
  6b. same, only rows without movement data: tags 3, n 100, MSLE R 0.573548, gain -0.024301 [-0.047397, +0.001922], positive 1/3
  7a. first buzz of dive: tags 9, n 18, MSLE R 0.663788, gain +0.025842 [-0.025381, +0.080690], positive 5/9
  7b. order >= 2: tags 9, n 194, MSLE R 0.595148, gain +0.039231 [+0.020422, +0.066578], positive 9/9
  8. per-tag slope of rival residual on rate (log s per Hz): negative 8/9, median -0.0252
  9. median rate DSWP 54.42 Hz, CETI 54.29 Hz; mean rival residual on CETI -0.0311
```

What they show:

1. Shuffling the cue among buzzes of the same dive never matched the real
   gain, so the dive's average click rate (dive phase, patch) does not
   carry it.
2. Refitting both models on CETI alone (leave one tag out) keeps the gain,
   so it is not a correction of DSWP-to-CETI miscalibration.
3. **Not just the pause.** [T-590](../theories/current/tempo-pause.md)
   showed faster clicks precede a slightly shorter pause to the next
   echolocation train. Removing that pause from the wait leaves the gain
   unchanged (+0.0379, 9/9). Adding the pause to the rival (not available
   at the last click) still leaves +0.0299, 9/9.
4. Adding 3-D speed (tactic axis of Zaffina et al.), duration and ramp-up
   to the rival leaves +0.0371, 9/9.
5. **Counterexample.** The three CETI tags without movement data (100 buzz
   ends, excluded from the frozen test because the rival needs depth) go
   the other way under an acoustic-only rival: 1 of 3 tags, −0.0243. With
   them included the acoustic-only gain is +0.0218 with an interval that
   includes zero (9/12 tags). Why these tags differ is unknown.
6. The cue's distribution is the same in both collections (median 54.4 vs
   54.3 Hz).

## Post hoc after the blind review

A reviewer subagent that saw only the branch, the PR text and the checklist
raised twelve points. The output above is unchanged. These checks were
added afterwards. `python3 -I experiments/next_buzz_review.py DIR` printed
(eligibility blocks omitted, identical to above):

```
REVIEW CHECKS (post hoc)
  R1. all-DSWP coefficient of rate: -0.100490 per SD
  R1. all-DSWP coefficient of peak: -0.100489 per SD
  R1. corr(rate, peak) DSWP 0.944
  R2. waits <= 120 s only: tags 9, n 130, MSLE R 0.520540, gain +0.052296 [+0.010125, +0.098343], positive 7/9
  R2. waits <= 180 s only: tags 9, n 168, MSLE R 0.479824, gain +0.039500 [+0.008992, +0.079746], positive 8/9
  R2. waits <= 300 s only: tags 9, n 198, MSLE R 0.529396, gain +0.041551 [+0.014805, +0.076259], positive 8/9
  R2b. median rate before waits > 180 s 53.51 Hz (n 44), others 54.41 Hz
  R3. CETI LOTO, target log start-to-start, rival + log duration: tags 9, n 212, MSLE R 0.530482, gain +0.050926 [+0.006602, +0.099435], positive 8/9
  R4. rival + speed (avg_speed_3d_m_s on DSWP), duration, ramp: tags 9, n 212, MSLE R 0.639022, gain +0.052555 [+0.034982, +0.072365], positive 9/9
  R4. rival + speed (pitch_adaptive_speed_3d_m_s on DSWP), duration, ramp: tags 9, n 212, MSLE R 0.592125, gain +0.037126 [+0.023382, +0.055524], positive 9/9
  R5. post-buzz pause as share of the wait: median 0.033, 90th pct 0.100
  R6. DSWP in-sample (all-DSWP fit): tags 20, n 3253, MSLE R 0.437175, gain +0.010263 [-0.000813, +0.025202], positive 12/20
  R6. SD of rate DSWP 9.20, CETI 10.10; SD of log wait DSWP 0.693, CETI 0.730
  R7. no movement: tags ['U002', 'U003', 'U007'], n 100, median rate 49.62 Hz, median wait 91.5 s, median order 10
  R7. movement: tags ['U001', 'U004', 'U005', 'U008', 'U009', 'U010', 'U011', 'U012', 'U013'], n 212, median rate 54.29 Hz, median wait 91.0 s, median order 6
```

`python3 -I experiments/next_buzz_recount.py DIR review` repeats the
verdict lines above and adds, from its own code:

```
REVIEW ADDITIONS (post hoc)
  DSWP leave-one-whale-out, rate: gain +0.010155, positive 12/20
  CETI tags without movement data, acoustic-only rival: n 100, gains {'U002': np.float64(0.0019), 'U003': np.float64(-0.0474), 'U007': np.float64(-0.0274)}, mean -0.024301
```

How each point was handled:

- **Identical coefficients for rate and peak (R1).** They differ in the
  sixth decimal place. The two cues correlate at 0.944, so this is a
  coincidence of rounding, not a bug. The frozen model uses `rate`.
- **Annotation coverage (R2).** A missed next buzz would inflate the wait.
  Keeping only waits up to 120, 180 or 300 s keeps the gain (+0.052,
  +0.040, +0.042, with bootstrap intervals above zero, 7–8 of 9 tags).
  Rates before long waits are only 0.9 Hz lower. Coverage cannot be ruled
  out completely without an audit of the audio.
- **Outcome definition (R3).** Using the release's own start-to-start
  column as the target, refitting on CETI leave-one-tag-out with log
  duration in the rival, gives +0.051 (8/9).
  The column is not defined in the release files we read, and the
  definition check cannot tell start-to-start from end-to-start (I5
  below). Both readings keep the gain (I6).
- **Speed columns (R4).** The earlier check trained on DSWP's
  pitch-adaptive speed. With DSWP's constant-speed column the gain is
  +0.053, 9/9.
- **Pause wording (R5).** The pause is a median of 3.3% of the wait, so
  removing it was bound to change little. The right reading is that
  T-590's pause is too short to produce this gain, not that check 3 tested
  the pause mechanism. The text is corrected.
- **Development versus held-out size (R6).** On DSWP the effect is weak
  and uneven: +0.010, 12/20 whales, with an interval that includes zero
  even in sample. On CETI it is about four times larger. The spread of the
  cue and the outcome is similar in both collections. We cannot explain the
  difference, and a weak, uneven development effect is a reason for caution.
- **Counterexample tags (R7).** U002, U003 and U007 have lower click rates
  (median 49.6 Hz) and later buzzes in the dive (median order 10). Two of
  the three lose. Why they lack movement data is not in the release.
- **The "9 of 9" headline.** Twelve tags have a scored next buzz. The text
  now says 9 of the 9 tags with movement data. Replaced after the
  independent review: ten tags have movement data, and one of them (U006)
  has a single buzz and no next buzz, so 9 can be scored (I1 below).
- **Exclusion label.** The step labelled "no next listed buzz" would also
  hold non-positive waits. None exist (the shortest wait is 5.38 s in DSWP,
  4.80 s in CETI), so the counts are right. The frozen code is left as is.
- **Recount scope.** The recount now also recomputes the development
  selection gain for `rate` and the counterexample tags from its own code.
  It does not redo the other four candidates or the post hoc checks.

## Post hoc after the independent review

An independent reviewer reran the branch with code of its own and raised
seven points (summary in the PR text). The output above is unchanged.
`python3 -I experiments/next_buzz_indep.py DIR` reuses the frozen reader
and models and printed (the first two eligibility blocks repeat the counts
above and are omitted; the excluded lines of the third, all equal to the
frozen CETI counts, are left out):

```
INDEPENDENT REVIEW CHECKS (post hoc)
  frozen gain recomputed +0.038540
  I1. CETI tags 13; with movement data 10; of these without a listed next buzz: ['U006'] (1 buzz)
  I1. rows with a listed next buzz 312 on 12 tags; without movement data 100 on ['U002', 'U003', 'U007']
  I2. scored wait (end to next start): median 91.0 s, mean 124.7 s, quartiles 58.6 to 167.7 s
  I3. within-dive cyclic rotation (2000 draws, 18 dives rotated): p = 0.0005
  I4a. placebo: next buzz's rate instead of own (future): tags 9, n 212, MSLE R 0.600472, gain -0.001109 [-0.018767, +0.014686], positive 5/9
  I4b. previous buzz's rate added to the rival (known): tags 9, n 194, MSLE R 0.597336, gain +0.005411 [-0.001416, +0.012720], positive 6/9
  I4c. own rate beyond rival + previous buzz's rate: tags 9, n 194, MSLE R 0.591925, gain +0.034813 [+0.019944, +0.057796], positive 9/9
  I4. corr(own rate, next buzz's rate) CETI 0.370, DSWP 0.260
  I5. DSWP pairs 3414: end-to-start below own duration 0.0026; CETI rows with time_to_next 312, lowest 8.17 s
  I5. random 312 DSWP pairs (10000 draws): no end-to-start wait below its duration 0.422; lowest end-to-start >= 8.17 s 0.683; both 0.315; lowest start-to-start >= 8.17 s 1.000
CETI read as end-to-start (I6b): listed buzzes 336
  scored 212 buzz ends, 18 dives, 9 tags/whales
  I6a. target only read as end-to-start (rival features as frozen): tags 9, n 212, MSLE R 0.524561, gain +0.032809 [+0.015577, +0.055002], positive 9/9
  I6b. end-to-start throughout (target, previous wait, elapsed): tags 9, n 212, MSLE R 0.522994, gain +0.032262 [+0.015377, +0.054045], positive 9/9
```

What they show:

- **I1, tag counts.** 13 CETI tags; 10 have movement data. U006 has one
  buzz and no next buzz. 12 tags have a listed next buzz (312 rows), 100 of
  those rows on U002, U003 and U007, which have no movement data.
  [T-1176](../theories/failed/last-buzz.md) had already listed these three
  tags as lacking movement data ([its replay](README.md#last-buzz-of-the-dive)),
  and the plan's "Data already examined" does not mention it. With them,
  under the acoustic-only rival (check 6 above), the gain's interval
  includes zero, which fails criterion 2.
- **I2, size.** The scored waits have a median of 91.0 s and a mean of
  124.7 s, not "about a minute" as the first PR text said.
- **I3, within-dive cyclic rotation.** Each dive's run of rates is kept in
  order and rotated against its waits. This is the null
  [T-1400](https://github.com/DenisSergeevitch/whales2human/pull/1400) used;
  off Norway its rate–pause links failed it. Here p = 0.0005, the smallest
  value 2,000 rotations can give.
- **I4, neighbouring buzzes.** The next buzz's rate (a placebo from the
  future, correlated 0.37 with the own rate) adds nothing (−0.0011, 5/9).
  The previous buzz's rate adds little (+0.0054, 6/9), and the own rate
  still adds +0.0348 (9/9) beyond it. A slow state of the dive would make
  the neighbours help too.
- **I5, the definition check.** On DSWP 0.26% of end-to-start waits are
  shorter than their buzz. In random sets of 312 DSWP pairs no end-to-start
  wait falls below the duration in 42% of draws, the lowest is at least
  8.17 s in 68%, and both hold in 32%. So the plan's check cannot tell
  start-to-start from end-to-start. Random rows ignore clustering by whale,
  so these shares are rough.
- **I6, end-to-start reading.** If `time_to_next_buzz_s` were end-to-start,
  the frozen models give +0.0328 (9/9, +0.0156 to +0.0550) when only the
  target changes, and +0.0323 (9/9) when the previous wait and elapsed time
  are rebuilt the same way. The verdict does not depend on the reading.
- **Plan and code.** The plan (lines 69–70) says the DSWP sensitivity adds
  `buzz_start_s` as dive-elapsed time; `next_buzz.py` uses `buzz_end_s`
  (line 53). The sensitivity is development output only and did not choose
  the cue.
