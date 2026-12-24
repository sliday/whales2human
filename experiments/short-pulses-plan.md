# Will an adult hold depth after clicks with short internal spacing?

@Waland2 with OpenAI Codex · exploratory · [T01](../theories/current/dive-intention.md)
and [T-166](../theories/failed/remote-voice.md). Can a possible small
caller's sound predict less vertical travel by a different, adult whale?
Shared shallow activity or a changing sound path could explain both.
Test a forecast first and challenge the age interpretation separately.

## Before any motion joins

I read prior results including [#85](https://github.com/DenisSergeevitch/whales2human/pull/85)
and [#287](https://github.com/DenisSergeevitch/whales2human/pull/287).
I counted roles, timing matches and pulse coverage in S19A including
later dates. A same-call comparison of young and adult recipients
looked too sparse (six possible shared non-wearer four-click pairs on
19 March, none on 12 May). Some adult focal labels have very short
pulses too. No sensor outcomes for this test inspected. These dates
are reused. No claim of new encounters or blind confirmation.

- Select one field adult per date from [S-T18 Table 1](../SOURCES.md#s-t18-tag-wearers).
  Development 114b, 119b, 061b, 078a, 085a, 090b in S01 development
  order. Freeze before one separate 103a replay (12 April 2016,
  S19A only). No F04 later dates for fitting, decisions or scoring.
- On B's recorder use [S19A](../SOURCES.md#s19a-retagged-deployment)
  Focal 0, Whale >1, IDN 0. On development require a unique matching
  [S01](../SOURCES.md#s01-dominica-dialogues) non-wearer start and
  first two gaps at S01 precision. No stable identity for A. Require
  two gaps ≥15 ms, total ≤2 s, no competing mark within 2 ms of any
  of the first three through decision. Decide at the first 10 Hz tick
  at least 20 ms after click three. Take first eligible then space
  decisions ≥5 s. Count missing coverage separately.
- Pulse intervals *inside* each of the first three clicks must all
  be 1–5 ms with range ≤0.20 ms. Flag if all <2 ms, adapting the
  calf screen in [S-T18](../SOURCES.md#s-t18-tag-wearers) without
  waveform validation. All other eligible openings are controls.
  Audit this cue against adult focal labels and linked openings on
  other tags using gaps and onset offsets alone. Conflicting categories
  for one event defeat treating the flag as a reliable age label.
- From [S06 v2](../SOURCES.md#s06-depth-and-posture) use trailing
  one-second median depth floored at zero. Predict the maximum
  absolute departure from current depth at 1, 2, 3, 4 and 5 s.
  History predicts the median outcome of the five closest earlier
  states at lags 10, 15, …, 300 s on B. Rank by squared distance
  in depth / 5 m, last and preceding signed 5 s changes / 1.5 m,
  pitch / 10°, past 10 s marked wearer and other start counts
  each / 3. Break ties by shorter lag. Require five states, finite
  inputs and follow-up on tag. Also compare repeating the previous
  five seconds' maximum deviation from present depth.
- Reduce History by 25% on flags only, a deliberately substantial
  prediction. Score mean absolute error (m) on flags within date,
  then weight dates equally. Print all cases and misses, exclusions,
  counts, shifts, date and five-minute deletion ranges. Also test
  the best common reduction from 0 to 100% in hindsight as a bound.
- Require ≥12 flags across ≥3 development dates and ≥5 on replay.
  With support retire for nonpositive saving in either sample.
  Candidate only if ≥5% better than History and better than repeat
  in each, still positive without any one development date and
  any occupied five-minute block, better than applying the same
  adjustment 10 s before the decision and above 95% of circular
  rotations of flags among eligible decisions within date. Otherwise
  inconclusive. Check movements already underway, overlapping voices
  and how much the biggest date contributes. No age inference without
  independent field identities. No assertion of hearing or response.

Planned command from root with pinned inputs outside the tree
(`D`), then repeat with `--replay`. Independently rebuild decisions and
key scores from source records before reporting.

```sh
python3 -IB experiments/short_pulses.py "$D"
```

## T-353 implementation decisions before scoring

S19A includes some malformed long tails (even 54 clicks for 40 gap
fields). Use S01 for competing marks and counts on development
including singletons, S19A on 103a. Match (tag, start, two gaps)
at 0.1 µs precision. Discard duplicated three-click attributions.
Count starts in (t−10,t], including the index start. Use the same
trailing median for pitch as for pressure. Sample zero is file
time zero. End coverage 30 s before the shorter of the Table 1
duration and the repo's release estimate where available. Use the
last complete earlier state if a longer lag lacks data (always five
nearest valid states). Compare only paired complete placebo windows.
Rotate by all offsets including zero for a single date. For several
dates draw 19,999 independent tuples (seed 353) and include identity.
Use 300 s blocks from file zero. The cutoff and forecast stay fixed.

For the age check, compare first-three pulse screens on same-day
openings within 1 ms per gap for the first three gaps. Require
unique links in a unique modal one-second onset-offset bin with
at least four matches. Check a fourth gap and alternative bins.
Use both labels, including focal, for this diagnostic. Also check
all the later available pulse fields for each flagged forecast.
These retrospective checks cannot change a forecast.

## After development, before opening the 103a outcomes

At [0df956f](https://github.com/Waland2/whales2human/commit/0df956f8adeb3a7d4dd1923fdc60e142dcd42432)
the 39 flags on five dates saved 0.02321 m against History but
lost to Repeat (0.55422 vs 0.27037 m). Row 3648 saved 0.42757 m
and has the opposite pulse screen on 119a. Both tags' first four
gaps agree within 0.009 ms, also discussed in
[#85](https://github.com/DenisSergeevitch/whales2human/pull/85).
Recalculate without that one decision and check all possible
reductions to Repeat as well as History. Check ±1 sensor tick,
and whether larger changes already preceded the opening. Compare
the same reduction on unflagged calls. Inspect adjacent matched
offsets and decoys around 3648. Keep these as challenges, with
no refitting, threshold changes or new predictions. Freeze the
original scoring code and use the same rule once on 103a.

## After replay

Replay lost 0.75327 m on ten alerts. The first independent recount
found 630 vs 632 development cases. It counted marks on the same
row as competing, whereas the scorer checked other series. S01
556, 1671 and 1672 put click four only 0.1–3.2 µs after click
three. With the original interpretation the recount agreed on
632 + 37. Preserve the stricter exclusion, rerun spacing and
check both versions. Also test clock shifts with unchanged acoustic
selection, and check timing links against reversed gap order. These
are sensitivities on the same recordings.

After reading [#26](https://github.com/DenisSergeevitch/whales2human/pull/26)
on updated main, also screen scored openings against an earlier
wearer prefix within one second on the same recorder, both gaps
within 2 ms. This post hoc echo check cannot change selection.
