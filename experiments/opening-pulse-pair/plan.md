# Which first click fits the tag's earlier calls?

24 December 2026 · @Serouce with OpenAI Codex · exploratory measurement
audit. First commit before scoring. No independent dates. The published T-737, T-748, T-914 and
#2616 outcomes, overlap checks in #2524, and example lines in #2616
were known. I checked the file inventory and format. No paired ranks
or new audio contrasts examined.

[The one-click sensitivity in #2616](https://github.com/Serouce/whales2human/blob/090b12cbcd3da8f01fafb786e1697d539a1a4182/theories/failed/join-pulse-clock.md)
kept 120 of 159 dissimilar starts on the same Dominica recordings.
If the reference matters, the **two actual opening clicks**, stripped
of order, should recover the table's wearer assignment better against
this tag's earlier calls than against a typical value from other dates
or just choosing the larger pulse interval.

[T-748](../../theories/current/audio-ipi.md) found low readings on
other voices. Errors or differences in level could make the choice
easy even with the wrong reference. [T-71](../../theories/current/voice-marker.md)
and [#1734](../../theories/current/ipi-reference-date.md) compared
calls or deployments. [#1733](https://github.com/DenisSergeevitch/whales2human/pull/1733)
asked about return time. [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)
studied overlap and [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538)
double marks. Here a blinded two-value rule gets no timing, level or
whole-call measurement from either candidate. Roles define the cases
and the answer key. Agreement cannot identify an animal.

## Cases and clock

Recover the [T-737](../wearer-join-plan.md) denominator with its
[reader](../wearer_join.py) at main `ff4b45271`. Use all starts with an
onset, without looking for a whole-call mismatch. Keep all recordings
of a day together. S01 and S19A are views of the same DSWP encounters.
All are spent, including the S07 excerpts. Repeat animals are possible.

| Year | Month-day and tag suffixes in this audit |
|---|---|
| 2014 | 04-16 106a/b, 04-24 114a/b, 04-29 119a/b |
| 2015 | 03-02 061b, 03-19 078a/b/c, 03-26 085a, 03-31 090a/b, 04-01 091a/b, 04-07 097a, 04-10 100a/b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133a/b, 05-13 134a |

1. Verify [S01 and S19A hashes](../wearer-join.sha256). Assign each
   S19A tag its modal matched S01 date (last entry by codaNUM2018,
   day/month/year or day-month-year). Halt on conflicts or no date.
   On each tag in file seconds, add the first min(40, nClicks−1)
   ICI fields to TsTo in exact decimal arithmetic up to the first
   nonpositive gap. Reach is the last known click. Complete means all
   n known and n ≤ 40. Focal 1.0 denotes wearer, 0.0 other, blank
   neither. Flag both rows when a wearer row and a row on a different
   tag that day have equal n and all stored gaps within 2 ms.
2. Sort by onset then CSV line (header 1). Join gaps ≤30 s from
   running reach. A complete wearer end E opens follow-up to the
   earliest of E+60 s, cluster reach and the next wearer start in
   that cluster. That start is an event, including ties at the limit.
   A flag starting in (E, stop] censors. An incomplete other call
   blocks [reach, reach+7 s), censoring if the block starts strictly
   inside follow-up. Drop origins overlapping a flag (start through
   reach intersects [E−60 s, E]), blocked at E, next wearer start ≤E
   or no positive follow-up. Require 457 flags, 1,002 intervals,
   959 events, 262 with any other onset in (t−1 s, t] at event t.
3. Count each such start B once. Require exactly one other onset A
   in that window, then E−60 s ≥ on, t+20 ms < off, then A+20 ms < t.
   Use the [T-1632 estimated attachment bounds](../behaviour-labels/deployments.csv)
   in tag seconds, tag suffix match. The 20 ms guard covers the
   accepted pulse interval, with no guarantee of time to react.
4. Reference at A is the median across ≥3 complete unflagged measured
   wearer calls on this tag starting ≥on and ending ≤A−20 ms. Each
   supplies the median of IPI1…40 strictly between 0 and 20 ms.
   Use each candidate's **IPI1 only**, both in that same open range.
   Drop missing reference then missing A then missing B. Print stage
   counts and offer line pairs with reasons and outcomes. Use exact medians (midpoint
   for even counts). No later candidate clicks in either feature.

## One score with paired controls

At t+20 ms, conditional on knowing one entry of each role, credit
1 for the wearer-labelled value nearer the reference in absolute ms,
½ for equal distance, 0 otherwise. The order-swapped score is its
complement. This audits a measurement after both starts, **not** a
prediction that B will start. Table marks and roles are retrospective.

Compare on identical pairs with (i) ½, (ii) taking the larger IPI1,
half on ties, (iii) the same distance rule with a generic reference.
For (iii) take the median of the other dates' medians of tag medians.
For each tag use all complete unflagged measured wearer calls (same
call median, minimum three) starting ≥on and ending+20 ms < off.
Omit empty tags and dates from this donor pool. Never use any view
from the scored date. No other fitting. Omit a whole date from both
cases and donors for each deletion check. Hold flags fixed.

Average within a date, then equally over dates with pairs. Compare
with the best **overall** of the three controls. Require ≥60 pairs
and ≥6 dates with ≥5 pairs each, else unresolved. Require ≥10
percentage points gain and positive gain dropping any single date,
else retire that margin here. Ten points would recover one extra
assignment per ten balanced choices. Report pooled counts, discordant
choices, deletion range, and the fraction with exactly one reading
within 0.10 ms (inclusive) of the prior reference and which one it is.
Also repeat the comparison removing pairs where either opening is
within 10 ms inclusive of any other marked click on the tag, and
separately omitting the clock-skip tags 078c and 091a from
the attachment table. Neither changes the
decision. No independent-click significance test. For both sensitivities keep
the original generic donors and recompute all scores on retained pairs.

## Does the opening have separate acoustic support?

One diagnostic, no rescue. [T-914](../../theories/current/stereo-caller-label.md)
reported 31 separated whole-call pairs in 37 and checked first clicks
against medians including those clicks. Its 4 µs boundary was chosen
on these data. Here **remove both first clicks from their references**.
Check how often both openings preserve distinct delays, including
cases where the pulse rule ties or errs. Compare with taking the louder
first peak. The two channels measure the same signal.

* Use [S07](../../SOURCES.md#s07-wham-clips) on 2 March 2015,
  sw061b. Verify [all pins](../stereo-caller-label.sha256), pair lines
  2–219 by REC in order of first appearance, then numeric Whale then
  line within REC, to clips 1204–1422 omitting 1390. Require stereo
  120 kHz, length within 2.5 samples of (Duration+1 s). Consider
  all single-onset pairs in this block and show the primary subset.
* Independently for each mark, centre on nearest sample (ties even)
  at 0.5 s plus elapsed from that row's start. Exclude if another mark
  on the tag lies within 10 ms inclusive, or the ±10 ms window is
  unavailable. Use only these 2,401 samples, 16-bit PCM / 32768.
  Apply fourth-order Butterworth 2–45 kHz both ways (SciPy SOS
  defaults). Choose earliest maximum summed absolute amplitude
  within ±240 samples. Reject raw peaks ≥0.999 in ±60 samples or
  either channel's filtered absolute maximum in ±3 samples ≤10
  times its median absolute value in the window.
* Use [M1](../stereo_caller_label.py) and [M2](../stereo_caller_label_posthoc.py)
  on that peak. M1 cross-correlates the centred 120 samples
  (−60 through +59) with Hann taper, zero padding to 240, Fourier
  interpolation ×32 within ±40 µs. M2 upsamples 240 samples ×8
  by polyphase filtering, correlates the middle 960 against shifts
  −39…39 upsampled samples, parabolic peak refinement. First maximum
  wins. Reject edge maxima or normalized correlations <0.70 in
  either. Keep estimates separate.
* Require both first clicks and ≥2 accepted later clicks per row.
  For **each** estimator require later medians >4 µs apart, first
  delays >4 µs apart, each first delay within 2 µs inclusive of
  its own later median. Report abstentions, failures and support,
  counts by 30 s cluster and dropping the largest. Also show the
  swapped assignment with the same requirements, and rank the two
  summed peak amplitudes (half on ties) on measurable pairs. Group by B's cluster, dropping the one with
  most candidates in each set (earliest on ties).
  Unresolved pairs remain in the denominator. A delay difference
  can reflect echoes, source motion or peak choice. Similar directions
  do not establish one source. There is no second recorder, verified
  direct path, hearing or behavioral attribution.

Replay from the root with `python3 -I experiments/opening-pulse-pair/run.py "$D"`
and `python3 -I experiments/opening-pulse-pair/check.py "$D"`.
Recount the paired result independently and check the waveform
diagnostic against source locators before reporting.
