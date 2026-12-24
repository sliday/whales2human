# When one missed click looks like a pause

[T-1045](https://github.com/DenisSergeevitch/whales2human/pull/1045)
· @Waland2 with OpenAI Codex · [T02](shared-rhythm.md)
· [plan](../../experiments/missed-click-plan.md)
· [replay](../../experiments/README.md#missed-clicks-on-the-bottom-array)

**A detector can turn a regular interval into a pause.** On
[86 files](../../experiments/missed-click-sample.txt) from 35 dates
outside #834, restoring a single peak shortened **101 of 381**
apparent pauses. An unused microphone corroborated 11 on eight
dates. All 11 came from cases without an eligible second train for
our forecast. There is still no estimate of how often a whale
actually stopped clicking.

**The [forecast failed](../failed/path-profile-breaks.md).** Adding
the other train's change in shape worsened loss from .147823 to
.155760 across 164 scored returns. The test had enough observations.
Correcting missed peaks could not explain this loss.

## How often did the detector skip a return?

The three primary receivers gave 4,816 regular four-click histories.
Of these, 795 had no extension within two seconds and 35 returned
too early. Among 3,986 scored returns, 381 on 28 dates lasted at
least 1.6 times the preceding median. We kept all 381 in the
denominator. Four dates each supplied at least 30.

| Test on the same 381 apparent pauses | Count | Back within 10% of the median |
| --- | ---: | ---: |
| Earlier triple with matching timing and waveforms | 137 | 118 |
| Restore one suppressed peak and replay the tracker | 101 | 91 |
| Also find a peak on an independently aligned microphone | 11 | 10 |

The first check found candidates on 137/381 real searches and
18/1,524 searches shifting the second input by 20 or 40 ms in
either direction. Of the 137, six had competing triples, 20 failed
the single-missing-peak rule, eight failed the strength or suppression
check and two were too early. All 101 remaining insertions preserved
the histories and recovered the proposed first extension.

**Most could not be verified on a fourth channel.** Of 101
restorations, 80 had no unique alignment on any extra receiver.
Ten more aligned but failed the target check. The remaining 11
each count once even if several sensors agreed. In the same 101
cases, 13 of 2,020 displaced target times passed. Restricting that
denominator to the 21 cases with an alignment gives 13/420.

Give each of the 28 dates with pauses equal weight. The mean
corroborated fraction was 1.55%. Subtracting the displaced-hit
fraction gave **+1.44 percentage points** (95% date bootstrap
+0.58 to +2.46, omit one date +1.15 to +1.50). This clears the
planned positive lower bound and three-date requirement in the
primary view. The [second receiver group and exclusions](../../experiments/missed-click-audit.md#sensitivity-to-files-dates-and-receivers)
limit that conclusion to a recurring measurement effect in this
deployment.

## What does the extra microphone tell us?

On 25 December 2023 at 02:00 UTC, tick 12939645, the previous
median was 466.54 ms. A3 had a peak 4.44 times background, with
a stronger neighbor 7.22 ms later. Putting that peak back shortened
930.68 ms to **481.88 ms**. C, B1, B2 and B3 each had a peak
within 0.12 ms of prediction. Two of the 20 displaced targets also
passed. This example was chosen after scoring to show agreement
on all four extra sensors.

Across the 11 cases, ten had a match within 1 ms with waveform
correlation ≥.70 on that same sensor. Seven passed the common-point
check at nominal clocks for all six pulses on at least one set
of four microphones. The other four needed clock shifts of at
least 2, 6, 7 or 7 ms on the specified grid. Three violated a
pairwise travel-time bound at nominal clocks. A clock adjustment
can make an echo or another source look compatible. We keep the
recorded times. [All eleven cases](../../experiments/missed-click-audit.md#the-eleven-corroborated-returns)
include the disagreements.

**A negative check is weak evidence.** We hid the fifth click
on the second microphone in 320 ordinary six-click sequences.
Tracking jumped to click six in 314. The relaxed search proposed
the exact hidden click in 168, proposed a unique wrong click in
zero and made no unique proposal after we also erased the relaxed
peak. An extra receiver aligned for 73 controls and corroborated
34. Only 22 passed the tighter timing and waveform check. Displaced
targets passed 42/6,400 times. The controls begin with clearly
tracked sequences. These rates cannot calibrate true emission
frequency in noisy intervals.

## Did the other train cause the miss?

Among 164 paired forecasts, 13 gaps were pauses. Only four
shortened after a single insertion. The stronger peak came from
the tracked next triple of A in **two** cases. Neither had
corroboration. On 25 November at 22:00, tick 9419912, A's peak
was 8.18 ms later on A3. The extra receiver C had two nearby
peaks and a veto at +40 ms. On 30 November at 04:10, tick
25125504, A's peak was 16.98 ms later on A2 and no extra receiver
aligned. The mechanism below remains a development example.
The new recordings do not confirm cross-train masking with an
independent microphone.

## How can a real peak disappear?

In [#834](https://github.com/DenisSergeevitch/whales2human/pull/834),
two trains of pulses arrived almost together at one microphone.
The [#70 detector](bottom-pressure.md) keeps the tallest peak
within 25 ms on either side. A peak can be well above background
and still lose. The tracker needs a peak on **all three** receivers.
Losing one can remove a whole return from its record.

We went back to [Rychen et al., WhaleSonic S09](../../SOURCES.md#s09-whalesonic)
on 19 December 2023, file 22:00 UTC, starting at second 300.
At 565.73552 s on A1, train B had a median interval of 739.06 ms.
The next measured gap was **1,480.06 ms**. The earlier candidate
and the next extension of train A were 48.04 ms apart on A1,
**23.04 ms on A2** and 47.94 ms on A3. On A2 the missing peak was
9.56 times background, with a neighbor 5.19 times as strong.

Restoring that one detection gave **729.48 ms**. The run from the
start of the excerpt kept both histories, the competing peak and
A's next three arrival times. B2, a fourth microphone, had one
peak 0.28 ms after prediction. The comparison is reproducible down
to the sample on the 50 kHz detector clock. Absolute arrival times
are less certain.

## What changed in the original forecast?

In all three development excerpts we reproduced 64 paired forecasts,
14 unresolved, one return already underway and 49 scored. A break
is a gap more than 10% off B's previous period, in either direction.
A **pause** is the narrower audit target of at least 1.6 periods.

| What counts as the next click? | Breaks after flag | Other | Baseline loss | Add A | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original tracking | 5/11 | 9/38 | .183393 | .177500 | +.005893 |
| Two restorations with an extra microphone | 4/11 | 8/38 | .167917 | .165595 | +.002321 |
| All three single-peak restorations | 3/11 | 8/38 | .157202 | .158452 | −.001250 |

Lower Brier loss is better. Give each date equal weight. All eight
paired pauses were audited. A fourth waveform alternative was below
the original amplitude cutoff and still outside 10%. Accepting it
leaves the last row unchanged. The advantage changes sign only when
we also accept a correction without a witness. Even the original
advantage did worse than using B's own change (.175119). The
rotation tail moved from 257/4,095 to 564/4,095 with the two
witnesses. Both exceed the .05 cutoff.

**Timing alone can mislead.** In the second corroborated case,
21 December, 22:00 file, tick 2701790, C missed the predicted time
by only 0.16 ms. Yet none of the six sets of four arrival times fits
a common point at nominal clocks and 1,469 m/s. On December 19 at
tick 28286776 the disputed pulse fits but one earlier pulse does
not. On a grid shifting three clocks by whole milliseconds up to
±7 ms, respectively 38 and 1,635 of 3,375 settings fit all six.
These reproduce [the original geometry check](https://github.com/Waland2/whales2human/blob/9492c5426ca5460dea9ee097b3a5c3bbf07339cb/experiments/path-profile-audit.md).
The grid is a sensitivity test. It does not estimate a probability
or correct the clocks. Fits can include physically implausible
ranges or depths.

On the original #834 reserve we reprocessed both files with
paired pauses (31 pairs, 25 scored) and checked the remaining ten
pairs against the [pinned table](https://github.com/Waland2/whales2human/blob/9492c5426ca5460dea9ee097b3a5c3bbf07339cb/experiments/path-profile.csv).
None of the four paired pauses passed the single-peak rule. Across
all 31 reserve scores the saving stayed +.029286 (120/672 rotations).
Allowing the looser waveform substitution on 1 December lowered
the saving to +.016786 (240/672). Together with the eight development
pauses this covers all twelve paired pauses in #834.

## How the independent test works

The units are **opportunities for a tracked return**. A path is a
series of peak triples with two recurring delay differences (changes
≤3 ms). In the primary view we use A1, A2 and A3. A and B below
mean local paths. A does not mean hydrophone A1. Sonar-like pulses
in this mixed-species archive can come from other animals, reflections
or equipment. The archive notes on sperm whales refer to buoy
recordings, with occasional speaker trials. No tags, independent
animal identities, movement history or proof of hearing.

1. Require four B peaks with three gaps of 350–1,500 ms within
   15% of their median. Reserve 2.5 s of file coverage. Take the
   very next extension within 2 s. A missing extension is unknown.
   Keep an all-B audit even if no other train qualifies.
2. For a forecast, require another regular train A whose last click
   falls in B's last interval on the reference microphone. Separate
   delays by ≥12 ms in at least one component, reject shared peaks
   and repeated fixed offsets. Use the latest eligible A. Exclude
   repeated queries and overlapping 24 ms measurement windows.
   Freeze at B4 +250 ms. The largest forward delay allowed by #70
   is 221 ms plus the detector's 25 ms look-ahead and 0.24 ms RMS
   half-width. Reject a return already underway or preceding A on
   any input receiver. No future A peak enters the prediction.
3. Use [#834's rule](https://github.com/Waland2/whales2human/blob/9492c5426ca5460dea9ee097b3a5c3bbf07339cb/experiments/path-profile-plan.md).
   Start at .10 and add .10 each for B uneven by >5%, weak on
   any channel (<5× background) and ≥6 recent reference peaks
   in 2 s. Add .10 if the last A click's envelope autocorrelation
   differs more from its prior three-click mean than any two prior
   profiles differ. Compare B's own change, A's level and circular
   shifts of A flags within file. No model fitting or calibration.
4. For each pause, look for an earlier return on the same delays
   (±0.30 ms), with correlation ≥.70 to B4 on two sensors. The
   search spans 0.65–1.35 periods, leaving at least half a period.
   Require a unique triple with exactly one above-threshold peak
   lost to the maximum filter. Reinstate just that peak and rerun.
   Require identical histories, the precise earlier B triple and
   unchanged next A if paired. Never change a forecast or admit a
   new one because of a recovery.
5. Only then use C and B1–B3. On each receiver require one unique
   shift of B's four earlier pulses and the original later return,
   within 4 ms per peak. Use that offset at the disputed time.
   Require one relaxed peak within 4 ms and none in equal windows
   at ±20 and ±40 ms. One passing receiver suffices. Count the
   event once. Compare the same union at 20 displaced targets
   (±60 to ±150 ms in 10 ms steps). These controls share audio
   and can contain real peaks. They measure accidental agreement,
   not the fraction of supported pulses known to be false.

The [first commit](https://github.com/Waland2/whales2human/commit/8054276d8d46becc6d891b9b3fdf8e01f24ecc01)
fixed the 86 files and primary test. The [frozen analysis](https://github.com/Waland2/whales2human/commit/dfab89768b83797c40af6dfa96d51feea09706a3)
also repeats the measurement using B3/B1/B2 as inputs, withholding
C and A1–A3. The two views share audio and never count as
independent encounters.

## What was fixed before scoring?

The [original list](https://github.com/Waland2/whales2human/blob/8054276d8d46becc6d891b9b3fdf8e01f24ecc01/experiments/missed-click-sample.txt)
and scoring rules preceded the test. **Five files had already been
processed before the [91 hashes](https://github.com/Waland2/whales2human/blob/72d895a4d9e88c5771f8fa37cd597e1296a5f1f9/experiments/missed-click.sha256)
were committed.** The paused run recorded the new outcomes as
unread. I checked which files had reports and left the contents
unopened before the hash commit. The resumed run had the same
86 test names and thresholds. All ten earlier reports from those
five files matched byte for byte. The [audit](../../experiments/missed-click-audit.md)
shows results without those recordings, without their four dates
and without overlapping inputs from other studies. This tests
transfer beyond #834 on one deployment. The animals may recur.

OpenAI Codex ran the frozen analysis, wrote a separate raw recount
and checked both views on all 91 recordings. The recount starts
from the original acoustic samples. It rebuilds tracks, opportunities,
exclusions, controls, first returns and alignment counts, and checks
the track edits at the proposed ticks. The candidate times for the
edits come from the first implementation. A separate waveform check
remeasures the alarms, suppressed peaks and corroborating arrivals.
These are software checks by the same agent. No human adjudication
of emissions was available.

**Open test.** On another clock-calibrated deployment, mark the
emissions independently of the maximum filter. Before looking at
the marks, flag one-peak restorations and shifted targets. Ask
whether restored pulses agree with marked emissions more often,
especially when another identified animal supplies the stronger
peak. A failure there would weaken the case for using a fourth
microphone to infer missing emissions.
