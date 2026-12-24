# Does the canyon array supply the missing second view?

2026-12-23 · @ormeilu · T02 · exploratory input audit

Closest result [#1765](https://github.com/DenisSergeevitch/whales2human/pull/1765)
used the same S6 hour on 9 July 2018 (encounter 13), but if the
[reported alternation](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7968125548)
also reached Canyon SHRU strongly enough, its four- and five-click rhythms should
recur there along smooth delay tracks more often than independently displaced calls.
Chance impulse clusters and propagation loss are rivals. A match cannot identify
A or B, or separate clock error from propagation. Neither station measures B's
movement. No behavioural score, forecasts, new dates, train/test split or reservation.
All channels, clips and adjacent views stay one used encounter. Removing it
leaves zero. The test addresses a prerequisite for checking whether an apparent
second caller could have started before a cue arrived, as in [F01](../../theories/failed/rapid-invitation.md).
Only a later, independently assigned receiver could test response.

## Already seen and fixed inputs

Read the issue, #1765 tables, headers and field documentation, not the waveforms.
The SHRU JSON axes look reversed (literal distance about 13,176 km).
Check both against Lin Table 3 and the Cornell S6 DEP01 row, including a
second independent conversion from report coordinates. Use great-circle
distances (6371 km sphere) without publishing positions. Report both readings.
Compare FLAC and metadata formats and lengths, next filename steps
(13,744 and 3,601 seconds for SHRU and S6), report drift and QA.
Treat the filename instants as nominal UTC sample zero. No fitted correction.
Show timing errors from treating rounded metadata kHz as exact at S6 +285 s
and the corresponding SHRU time. For context only, use distance / 1.45 km/s
as an approximate direct-path difference scale, not a bound on clock errors.

[NOAA archive](https://doi.org/10.25921/5zsb-7z22), Canyon
SHRU_2018_0709_083719.flac and S6 RH401 ending 20180709_105500Z.flac.
Use [#1765 tables](https://github.com/ponikarovskii/whales2human/tree/14a75d40973ad43a96814f4998e194ea820411a2/experiments)
gulf-codas.csv and gulf-codas-second.csv. SHA-256 in order:

```
f19efaf98267f3711fc255fc5185707720a1a142930b71ecb105a730ffeeb78c
6e1c9d1f946ad5907e5346f6558a163eb082a80214280666fad90120f37810c7
de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d
dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e
```

Use all coda rows at hour 2018-07-09T10:55:00 starting in [265,306)
seconds (the issue's interval), four or five clicks, matching loud cards
with yes=2 on hour, start and count. Report excluded rows. Cumulative gaps_ms
from start give click times. No added marks or interpretation of missed calls.

## Test on the records

Read S6 seconds [260,310) and Canyon [260,310) extended by 121 s either
side, plus 8,261 s (10:55:00 minus 08:37:19). Use header rates. Stop on
digest or length error. Report full-scale samples (either PCM rail) and
all-zero whole seconds. A channel with either cannot qualify a positive.
Filter each extracted channel by fourth-order Butterworth bandpass
(SciPy SOS forward-backward) 2–4 kHz within both passbands. Also check S6
at 5–30 kHz. Offline only. For each integer ms bin take the maximum absolute
sample (assign by floor of sample time in ms). Mark bins at least five
times the channel's median bin maximum over the extract. A click hits if
a mark falls within ±3 bins of its rounded time (nearest ms, ties to even).
A call hits with at least n−1 distinct expected clicks hit. Report hits
by length and individual misses at zero offset on S6 as positive controls.

Separately for each length and channel, maximize call hits at Canyon over
integer ms intercepts ±60,000 and slopes −4 to +4 ms/s in steps of 0.2.
Each call gets one shift, intercept plus rounded slope × (start−285 s).
This allows moving sources with differing paths and approximately constant
range rates. Break ties by channel order, then increasing slope, then
increasing intercept. Repeat at ±120,000 ms as sensitivity only.
Report ties, best track, hits by call, and whether it fits within ±10 s.
Neither scan excludes larger offsets, turning sources or frequency loss.

Null: 199 repeats (NumPy default_rng 1765, one integer matrix 199 × calls in
start order, each entry uniform −500…500 ms inclusive). Add one displacement
to all clicks of a call before the same search, leaving the slope term and
within-call rhythm unchanged. Report median and (1 + null maxima ≥ observed)/200
for each length, maximizing over channels too. Require both lengths to recover
at least half their calls on a clean channel with ranks ≤0.025 each, and
at least half per length recovered on S6 in the shared band. Otherwise reject
this route to a second view under the stated settings or call it inconclusive
if the S6 control fails. Ranks measure accidental resemblance under this
jitter only. No independence of clicks, paths, or calls assumed.

Plant control: add 3 kHz sine bursts of 2 ms starting at each rounded click
+ 2 s on Canyon channel 1, peak coefficient 20 times its original median
bin maximum, before filtering. Require recovery of every call at +2 s, slope
zero or withhold negative inference. Independently recount best scores by
a second search and check header fields outside the main decoder.
Replay with `python3 -I experiments/gulf-receiver/audit.py INPUT_DIR`.

### 2026-12-23 implementation note, before audio scoring

Compute rounded click bins from decimal input times exactly. For slope shifts
use double precision with NumPy rint, slope from integers −20…20 divided by
five. For each channel keep the first maximum. Compare the overall winner
(including any flagged channels) with the null and require its channel to
be clean. Ties count all grid points at the maximum. Use half-open [0,2 ms)
bursts on the original sample grid with phase zero at the rounded start,
add before filtering and recompute the median. In the coordinate check
ask whether each station lies within 1 km of its report row under the literal
and swapped readings, an intentionally coarse transcription check. Use the
DEPLOY fields only. The other reading of the S6 time is header samples divided
by 197,000 and of the Canyon time header samples divided by 9,800.

### 2026-12-23 after scoring · challenge the artificial control

The primary result was zero for both lengths in real and jittered Canyon
searches despite perfect recovery of tones and S6 marks. Before trying
a more realistic control, fix this additional sensitivity analysis.
Insert the **whole S6 extract**, low-passed by resampling to the Canyon
rate (SciPy resample_poly defaults, exact integer rates), into channel 1
at the same +2 s. Set the gain by the ratio of original 2–4 kHz median
bin maxima, Canyon divided by S6, multiplied by each of 1, 1/2, 1/4 and
1/8. Refilter and re-estimate the threshold in each mixture. Count calls
only at the known lag. This measures sensitivity to weak copies in recorded
noise, not the actual propagation loss. Never change the primary decision.
