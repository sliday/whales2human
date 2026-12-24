# Does waiting for a second pulse buy a better warning?

T02 · @ormeilu with OpenAI Codex · 23 December 2026 · exploratory measurement audit

Closest is [#864](../../theories/failed/audible-start.md) on the same 17
[S04](../../SOURCES.md#s04-may-recordings) excerpts of 20 and 23 May 2018.
If isolated transients spoil that opening detector, requiring a second
similar pulse should suppress unsupported alarms and improve prediction
of a B mark **by the decision time**. If apparent confirmation instead
comes from later sound, the same accepted pairs will often arrive too late.

I read #864's results and code, [#794](../../theories/failed/marked-grid.md)
(hypothetical label delay), [#1602](../../theories/current/warning-deadlines.md)
(window completion for a pause), [#908](../../theories/failed/pulse-recovery.md)
(insertions around returns), [#1647](../../theories/current/missing-codas.md)
(missing labels) and [#1797](https://github.com/DenisSergeevitch/whales2human/pull/1797)
(other dates, S19A counts). Checked open PRs including #296 and #1777 and
[requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh test here. No new scores viewed. Respect the
[joining stop](../../theories/current/joining-summary.md#next-test).
This tests an instrument, not why whales join.

## Fixed sample and clock

Verify [worksheet](../inputs.sha256) and [audio](../may-audio.sha256)
SHA-256 before use. From the 27 launch pairs exclude sw140b 7,8,28,30,31,33,36,38
(missing roles), 140b 27 and 143a 8 (source doubts), as in #864. Keep
each date together, fitting each direction separately.

| Date | Include sw..._Coda_... | Reuse |
| --- | --- | --- |
| 2018-05-20 | 140a 2,3,15,16 and 140b 11,12,13,14,25 | omit alternate 140b views 19,21,26 entirely. Drop 140a 15,16 together in sensitivity because of disputed credits in #864 |
| 2018-05-23 | 143a 1 through 7 and 9 | one recorder, no duplicate dates claimed |

Use sheet one, every data row, all nonempty arrival cells from column
five sorted as exact spreadsheet numbers. Column two 0 pools A, 1
gives B. First time is the marked opening. No identity, movement,
attachment, emission or hearing inference. Mono 60 kHz, sample zero
at file zero, no inter-tag alignment or assumed path, offset or drift
correction. Unknown mark error. Only prior B marks are supplied at
test time. This is conditional on retrospective B attribution.

Copy [#864's clocks and history](../audible-start/run.py) at 29c244dd6.
Every 200 ms from 3 s through the last full 200 ms horizon, predict
any B opening in [t,t+.2) if last strictly prior B opening is 1–8 s
old inclusive. Keep terminal opportunities. No mark means no recorded
target. History has age, log age, previous start gap (0 if absent)
capped at 10 s, gap available, absolute age minus gap magnitude
capped at 10 (use uncapped gap), B starts in last 8 s, B click counts
in last .2 and 1 s. In each of [t−.8,t−.2) and [t−1,t) add maximum
peak, median noise, mean low-band level and count of peak > noise+12 dB.
Intervals are left closed, right open.

## One change to the detector

Use [#864's audio functions](../audible-start/audio.py) unchanged.
Nonoverlapping complete frames of 600 samples (10 ms). Levels in dB
use 10 log10(power + 1e−14). Peak is maximum squared adjacent sample
difference within frame. Noise is median peak across previous 100
frames (left pad peak with zeros). Low level is summed squared modulus
of DFT/600 at bins 1–19. Fit logistic A opening in frame vs all other
frames from index 100, scoring earlier frames zero. Inputs are levels
at bins 1–19,20–49,50–99,100–179,180–299, peak, peak minus dB mean
squared difference, noise, peak minus noise and minus maximum peak
in each previous 20 and 100 frames, count above noise+12 in previous 100.
Train on opposite date, leaving each training file out to predict its
own scores for the downstream fit. For both logits standardize by
training population mean and SD (floor 1e−6), clip to ±10, minimize
summed natural log loss plus half ridge times sum of squared slopes,
unpenalized intercept. Ridge 5 for frames and 10 for B forecasts.

Raw cue is maximum opening probability over frames starting in
[t−.8,t−.2). Confirm each candidate frame j at the end of the **first**
frame k from j+6 through j+45 whose peak exceeds its own noise by
>12 dB and differs from j's peak by ≤12 dB. This broad 60–450 ms
search avoids immediate multipulses and permits uneven gaps. It
does not identify the source. Confirmed cue is maximum over candidates
confirmed by t, zero if none. No future samples or row endings. Log
earliest alarm time at probability ≥.01 (roughly tenfold frame prevalence
in #864), assuming zero compute time. Also impose 100 ms extra delay
and shift the cue band 1 s earlier with the original deadline.
Refit B models on training clocks for baseline alone and with one cue
at a time (raw, confirmed, delayed, older, supplied A opening in band).
Report B probabilities ≥.10 as alarms, hits, extra alarms and misses.

Predict confirmed saves ≥1 nat/1,000 clocks vs baseline averaged
equally over dates and beats both baseline and raw on **each** date.
Also require fewer ≥.01 flagged clocks without marked A in band than
raw on each date, better mean than older and positive mean without
sw140b (refit). Otherwise retire. Inconclusive below 30 B positives or
10 marked A clocks per primary date. Two dates cannot resolve small
differences or establish population precision. Show each date alone,
fixed-fit single test file deletions, removing 140a 15/16 (refit),
and clocks without B clicks in prior .2 s. Show costs on positive
and negative clocks separately. Recount flags and misses independently.

## Attribute losses without selecting on B

On all clocks at .01 separate no raw alarm, raw without confirmation
anywhere through j+45, confirmed only after t, and confirmed by t.
Use available frames only, count incomplete searches separately.
Later confirmation is diagnostic only and can use the target itself.
Cross-tabulate with A in band and B outcome. At the exact marked A
frame separately check recovery, latency, competing B marks within
±10 ms of either first or second A mark and effect of allowing ±1
frame on the opening timestamp (any qualifying frame in band).

Test overlap directly on the same A frames. For each distinct A
opening represented in these clocks with full j+45 and second mark
in frames j+6 through j+40, take the earliest B opening frame in
the file at least 2 s from j (frame starts). Skip if absent.
Add that 600-sample frame at native amplitude, clip to [−1,1],
once atop A click two and separately five frames later as control.
Recompute affected peaks and rolling noise. Count .01 confirmations
through j+45, losses and rescues vs unedited, and clipped mixtures.
Keep j's probability fixed. This offline stress test isolates the
confirmation step. It cannot estimate natural overlap frequency.

Run `python3 -I experiments/pulse-confirmation/run.py DATA` with
DATA/S04 holding the 34 files. Print clock support, losses, alarm
tables, file locators and counterexamples. Check prefix invariance
and reconstruct pivotal counts by a second route before reporting.
