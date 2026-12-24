# Does the detector manufacture a change of pace?

@Waland2 with OpenAI Codex · 2026-12-21 UTC · [T02](../theories/current/shared-rhythm.md)
· [#70](../theories/current/bottom-pressure.md) · [#834 at 9492c54](https://github.com/Waland2/whales2human/tree/9492c5426ca5460dea9ee097b3a5c3bbf07339cb)

## Before scoring

I read #834's examples and aggregate scores, #70 and related array
work, the detector, the archive guide and recording descriptions.
Files are downloading. I have not measured waveforms or inspected
new outcomes. Develop and check on S09 December 19 and 21 only.
Reproduce #834's 22:00 UTC example from second 300 on Dec 19,
including the two next triples, one-peak intervention, held-out B2
and break prediction. Use Dec 21 at 22:00 as a challenge. These
dates have already been scored. They cannot confirm the finding.

**Test once after freezing code.** Use Rychen et al.
[S09](../SOURCES.md#s09-whalesonic), 7-channel bottom FLACs.
[Fixed list](missed-click-sample.txt) includes 02:00 and 22:00 UTC
on every date in the continuous release outside #834's 17 dates,
plus the first ten-minute boundary at or after the start of each
remaining buoy recording mentioning sperm whales in the overview
(rows 2–4, 7, 15, 23, 28, 29, 31, 35, 36, 65, 66, 82, 86, 89).
Keep even zero yields, report unavailable data, no replacements.
Each UTC date is one group regardless of views or files. These are
different recordings within one deployment. Other work used some
buoy dates. Some files include speaker trials and other species.
No assertion of new animals, confirmed species, or receipt of a cue.

## Two explanations

1. A conspicuous change in train A's pulse profile precedes a break
in B's regular timing, even after correcting missed returns.
2. A detector that keeps only a local maximum can hide B's next
click on one receiver. This can make an ordinary interval look like
a pause. The suppressor might itself be A's next click. Another
explanation for an apparent recovery is a chance alignment or echo.

Use #70 on A1–A3. Repeated arrival delays define local paths. Take
each B with four regular peaks, enough follow-up and a first
extension after 250 ms through 2 s. No extension is unknown.
A pause here means a measured gap ≥1.6 times B's three-gap median.
Report the fraction of pauses that can be shortened by restoring
**one** above-threshold peak hidden inside ±25 ms, among all
eligible B returns and among #834 pairs. Count all pauses in the
denominator, including failures to align a fourth receiver.
Count separately a return to within 10% and the exact #834
mechanism where A's first extension supplied the suppressor.

Use the #70 relaxed detector (±3 ms, 2.3× background), 0.65–1.35
periods after B with ≥0.5 left, both relative delays within .30 ms,
within-channel waveform correlation ≥.70 on ≥2 receivers. Require
two original peaks and one suppressed at ≥2.8×. Reject competing
solutions. Restore that peak only, rerun unchanged tracking, require
unchanged histories, exact earlier B extension and unchanged next
A for pairs. Require the reinstated observation after prediction.
Report looser waveform-only substitutions separately.

**Withheld receiver.** Keep C, B1–B3 out of detection, assignment,
forecasting and candidate selection. As in #834 independently align
B's four peaks and original return using strong peaks, exactly one
offset per receiver within ±1.5 s (C) or ±3.5 s (others), ±4 ms
residual. Score the omitted peak last. Require one relaxed peak
within 4 ms and none at ±20 and ±40 ms. One or more passing
receivers is one corroboration. Check physical compatibility and
report waveform and clock sensitivity. Check alignment failures.
Use the same union and veto at 20 false targets displaced by
±60, ±70, …, ±150 ms. Also shift A2 by ±20 and ±40 ms in the
three-channel search. These estimate accidental matches, not a
biological false discovery rate. Calibrate detection in ordinary
six-pulse series by hiding the penultimate click, and challenge
the search after deleting its peak. Freeze details before reserve.

Require corroborated recoveries on ≥3 dates and a positive lower
95% date-bootstrap bound on the mean excess over displaced targets
among dates with pauses before describing a recurring effect.
Show pooled counts, date means, no-witness cases, a leave-one-date-out
range and individual misses. Fewer than 30 pauses on ≥3 dates or too
few alignments to test recurrence leaves frequency uncertain. A
three-channel repair alone is evidence about software, not emission.

## Behavioral comparison

Reproduce #834's decision at B4 +250 ms on A1. A ended in the last
B interval, two distinct four-pulse histories, no reuse of queries
or overlapping 24 ms windows. Add .10 if A's last 4–20 kHz envelope
autocorrelation differs more from its earlier mean than any two
earlier profiles differ. #70 starts at .10 and adds .10 each for
uneven B, weak B and busy recent background. Predict >10% deviation
from B's median. Reject early or reversed order. Compare Brier loss
on identical forecasts before and after corroborated corrections.
Also show single-peak-only and loose alternatives, B's own change,
A's level and within-file rotations of A's flags. Movement, hearing
and direct paths are unknown. No test of swimming or causation.

Use equal weight per scoring date, 95% date bootstrap, omission of
each date, missing-outcome bounds. As in #834 require ≥40 returns,
≥10 flags and ≥10 returns on each of ≥3 dates, saving ≥.002,
beating both rivals, positive lower bound and leave-one-date-out
savings, rotation tail ≤.05. Failure of the point target with
support rejects the rule. Weak support or failed robustness leaves
it inconclusive. Report any sign or decision change even on spent
dates, separately. No training on reserve. Recount decisive cases
independently. Planned replay from root with a hashed audio directory
is `python -I experiments/missed_click.py DIR` followed by a
summary of per-file results and every attempted repair.


## Development log and pre-reserve checks

[Original plan](https://github.com/Waland2/whales2human/commit/8054276d8d46becc6d891b9b3fdf8e01f24ecc01)
· [first implementation](https://github.com/Waland2/whales2human/commit/d7b4b3c)
· [T-1045](https://github.com/DenisSergeevitch/whales2human/pull/1045).

December 19 at 22:00 reproduced 18 pairs, 15 scores, A saving
.02400, .01067 with the B2-supported substitution, −.00267 with
both waveform alternatives. Across all B, 16 pauses, six single
restorations, two with extra support. One of those has **two**
witnesses but misses a pairwise propagation bound at nominal clocks.
Keep every result and require separate reporting of physical fit.
Also replay the next development file (22:10) to cover all #834
examples. Only the first excerpt scored so far. No reserve outcomes.

Fix these details before testing. Show the first unmodified return
in the tracker, counting missing tracks separately. For each
corroborated repair check the six pulses against the nominal
1,469 m/s common-point model and the full fixed-clock grid of
#834. Also show what survives requiring ≤1 ms timing residual and
correlation ≥.70 on the same withheld receiver. Neither diagnostic
chooses the primary correction. Treat the 20 false-target probes as
one mean per event. Report their union over exactly the same aligned
sensors. Take the equal-date mean of (hits minus mean decoy hits)
divided by **all** pauses on that date. Use 10,000 date resamples,
percentiles, seed 1045. Rotate A indicators inside each file of
scored pairs, 9,999 draws plus observed or exact if ≤10,000 rotations.

The initial control code counted filtered proposals and did not
actually remove an input from tracking. Replace it with this
challenge. In each 30 s bin take the first eligible B with two
more extensions each within 10% of its median and combined ≤2 s.
Remove click five on A2 alone from the primary detector. Rerun.
Count cases in which the original history now skips to six.
Regardless of replay, ask if the relaxed timing and waveform search
recovers exactly five from the forced gap. Count unique wrong
A2 proposals too. Repeat after erasing the known A2 peak even
from the relaxed list. No strength or replay veto for this
false-proposal check. Independently test the true fifth click
and displaced guesses on the withheld receivers. The 22:00 excerpt
gave eight doubled intervals in eight deletions and only three
exact proposals, none after erasure. A negative search is weak
evidence. This measures performance on already tracked marks.

**Separate sensitivity to receiver geometry.** To challenge receiver
selection, repeat the same protocol from B3/B1/B2 in that order
(their nominal travel limits fit the three #70 search windows).
Withhold C/A1/A2/A3. Keep C out of both searches. Never pool the
views, count them as new dates, or promote this secondary result
if the primary test fails. Also show pairs with A preceding B4 on
all three microphones and B's own pace already stable (every prior
gap within 5% of its median). No tuning of thresholds or alarms.


## Extending the reproduction, before examining any new recordings

The published #834 table at 9492c54 contains four more pauses on
its original reserve. Recompute the full 105-row behavioral comparison
from that pinned table and audit **all** twelve parent pauses from
audio. This requires two more spent files, Dec 1 at 01:30 and Dec 7
at 08:30. Check the decision inputs and scores on every pair in
those files. No other file has an eligible parent pause. This is
a retrospective check. Do not mix any of those dates into the
independent sample. No change to the 86 reserved files.


## Other studies on the same deployment

After launching the frozen jobs, before reading new results, I
compared the list to [#411's input hashes](https://github.com/9yocat-rgb/whales2human/blob/af912e15d19bada60e3f3f2fbbc683c2b044c548/experiments/repeated-wait/inputs.sha256).
Its alternating-wait test uses 25 of these files, the 22:00 UTC
files from December and January. Report sensitivity omitting those
files and omitting their whole dates (leaving November). The primary
comparison is on different dates from #834. No guarantee of novelty
relative to the whole repository, including earlier work on buoys.

## Input audit before inspecting the new outcomes

2026-12-23 UTC. The [86 names](missed-click-sample.txt) are unchanged from 8054276
apart from line endings. **The hashes were late for five files.**
The paused December 21 run had written results for both views of
the first five names in that list (UTC November 26 at 11:30 and
14:50, November 27 at 21:40, November 30 at 04:10 and December 3
at 02:20). The handoff recorded the new outcomes as unread.
I checked which reports existed and left their contents unopened.
The development results above were known. No new test outcomes
were read when preparing the [manifest](missed-click.sha256).
For those five files the manifest documents provenance after the
first computation.

Require the complete manifest, check the layout and all requested
bytes before running the detector, then replay into an empty directory.
Compare the five previous pairs of reports after the replay. Keep all
86 in the primary test. Also show the result excluding those five
recordings and, separately, their four UTC dates. Preserve the planned
#411 exclusions. No replacement, refit or change to the scoring rules.
[#1064](https://github.com/dreamdes7/whales2human/blob/6bfaa98d83a5cf3476b9bb2c5f8e09b0417eaa44/experiments/bmh-3d-pace.sha256)
uses six of these files and shares 25 dates. Report an additional
check excluding those six files together with #411's 25. All such
checks are sensitivities to reuse. Only the full primary test
determines the verdict.

### Details from the frozen implementation

These are transcribed from [dfab897](https://github.com/Waland2/whales2human/tree/dfab89768b83797c40af6dfa96d51feea09706a3/experiments)
to allow a separate recount. Times are inclusive unless specified.
A tick is 20 µs. Use all 600 s except on 19 December 22:00, where
the run starts at 300 s. No alignment adjustment before detection.

1. As in [#70](bottom_pressure.py), apply a causal fourth-order
   Butterworth 4–20 kHz bandpass at 200 kHz, initialized to zero.
   Keep every fourth sample from the first. Use RMS over 25 ticks
   centered on each tick. Search from 1.1 s into the excerpt to
   0.1 s before file end (exclusive). For a tick `t` the background
   is the median of 50,000 RMS values starting at `t−50013` rounded
   down to a multiple of 5,000. Require positive background. Primary
   peaks are maxima over ±1,250 ticks at ≥2.8 times background,
   relaxed over ±150 ticks at ≥2.3. Ties for the maximum qualify.
2. Process reference peaks in time order. Try all unused second
   and third peaks within 221 and 200 ms respectively, separated
   from each other by ≤207 ms. Expire a path after 2 s. For each
   triple match both delays to the last delays within 150 ticks.
   Extend the unique longest match, retiring the other matches.
   On a tie retire all matches. Without a winner seed one path per
   triple, in ascending second then third tick order. On extension
   occupy the last two triples' second and third peaks. Retire
   singletons using occupied peaks or the winner's initial reference
   tick. Test a path when extended, with `t < 597.5` seconds.
3. For a pair, no A and B history clicks may share a tick on any
   sensor. For every cross-history combination at least one delay
   must differ by ≥600 ticks. Reject if any three of the 16 reference
   time differences span ≤400 ticks. Among regular distinct A paths
   ending strictly between B3 and B4 on the reference sensor, take
   the latest, breaking ties by higher path ID. Then reject either
   query reused on this file and view, or any two of the eight
   ticks less than 1,200 ticks apart on any detector channel.
4. For each reference click filter 56 ms starting 44 ms before its
   peak. In the final 24 ms take 240 successive mean powers over
   20 samples each. Level is 10 log10 of the greatest five-bin
   moving mean. Subtract the mean from the square roots of the 240
   powers, form the autocorrelation sums at lags 10 through 100
   bins and normalize this vector to unit length. Compare Euclidean
   distances as above. Weak means any B4 ratio <5. Busy means ≥6
   primary reference peaks in `[t−2 s,t)`. Uneven means a B gap
   deviated by >5% of the median. Apply the same test and tracker
   to both views separately.
5. For a candidate take each B4 template from 120 samples before to
   120 samples after its tick, right endpoint excluded, and maximize
   absolute normalized correlation over offsets −80 through +80 raw
   samples at 200 kHz. Use the first qualifying triple in time order
   for the loose comparison even if several qualify. For a one-peak
   restoration both the suppressed tick and the earlier reference
   return must be strictly after the 250 ms decision. If paired,
   require the restored triple after A's query on every detector.
   Insert only that peak. Preserve the path IDs and all history ticks
   and require the first later A extension to agree, including absence.
6. A fourth-sensor alignment must have coverage of the full search
   span plus 4 ms at both ends of the five-peak history and return.
   Try each strong peak near B4 as the offset anchor. Require exactly
   one strong peak within 4 ms at each of the five predicted times,
   and a unique such offset. The withheld waveform comparison uses
   the same template and lag rule on that sensor. For the geometry
   check subtract squared propagation distances, solve the resulting
   quadratic, and require nonnegative ranges agreeing to <0.0001 m
   on all four receivers. Only the clock-grid diagnostic varies timing.
   Use each fixed offset triple for all six pulses but allow separate
   positions. No depth or range prior. A nominal fit requires all
   six pulses on the same four sensors.
7. A break uses strict >10%. Average squared probability errors
   within date, then across dates having scored returns. For missing
   bounds include every issued pair, assigning all unscored outcomes
   first to no break then to break. Dates with pauses enter the
   recovery comparison even if no witness aligns. Use the 250th and
   9,750th ordered bootstrap draws. Use seed 1045 independently per
   comparison and count ties in rotation tails.

## After scoring on 2026-12-23 UTC

The [manifest and checks](https://github.com/Waland2/whales2human/commit/72d895a4d9e88c5771f8fa37cd597e1296a5f1f9)
preceded the full replay and inspection of the new results. All
ten earlier reports matched byte for byte. No changes to the
scorer, sample or decision thresholds after seeing the outcomes.
The [exclusions](missed-click-audit.md) follow the input audit above.
The [pooled average and comparison of busy and quiet dates](../theories/failed/path-profile-breaks.md#why-the-flag-looked-useful)
are exploratory. We chose the two additional [replay examples](README.md#missed-clicks-on-the-bottom-array)
after scoring. The [14-file review](README.md#replay-all-supported-and-paired-restorations)
selects on observed outcomes too. Neither selection affects the test.
