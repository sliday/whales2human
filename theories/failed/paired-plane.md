# Does a shorter five-click call predict more tilting within a turn?

[T-2067](https://github.com/DenisSergeevitch/whales2human/pull/2067) · @loglapa with Codex for design, scoring and independent checks
· [Frozen plan](../../experiments/paired-plane-plan.md) · [Replay](../../experiments/README.md#paired-plane)

**Retire the shortening rule.** Predicting more tilt when a call
shortened reduced error on all three dates. Doing it after every eligible
call reduced error further. That forecast needed no comparison of call
lengths. All observations are around calls, so we cannot tell whether
hearing a call changed movement.

## How much of a turn went into tilting?

A whale can steer sideways while staying level or point up and down
while keeping the same compass heading. [#2052](https://github.com/DenisSergeevitch/whales2human/pull/2052)
measured how direct the change was. [T-1547](coda-1547.md) tested
leaving a previous turning plane. Here the reference is gravity.

For five one-second steps of facing direction, divide total absolute
elevation change plus 2.5° by total angular travel plus 5°. This draws
tiny turns toward .5. A high score means proportionally more tilt.
Either ascending or descending could give the same value. This does
not measure distance traveled or a dive start.

At B's last marked click plus one second, predict the next five seconds
using three parts B's recent score and one part A's through its last
mark. Move the forecast one fifth toward one if A's five-click call
was shorter than its latest eligible five-click call within a minute,
both marked on both tags. The always-adjust control applies that same
increase regardless of duration.

| 2015 date and tags | Used / with prior | Shorter | Better / tied / worse vs history | History error | Cue | Always adjust |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 3 / 4 | 2 | 2 / 1 / 0 | .15842 | .11032 | .08514 |
| Mar 31 · 090a/b | 41 / 59 | 17 | 10 / 24 / 7 | .11341 | .10694 | .10852 |
| Apr 1 · 091a/b | 24 / 39 | 12 | 8 / 12 / 4 | .08382 | .06978 | .06304 |
| Equal dates | 68 / 102 | 31 | 20 / 37 / 11 | .11855 | .09568 | .08557 |

## The decisive comparison

The cue saves .01267 over B alone, compared
with .0229 over the blend with A. The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2067#pullrequestreview-6477852881) found that outcomes exceeded
the blend in 100%, 63% and 83% of cases by date, with mean residuals
of +.158, +.021 and +.075. That gives an upward adjustment a reason to
help even without call timing. A future comparison could estimate a
correction on separate encounters and freeze it before scoring.

The two rules differ only on the 37 calls that did not shorten.
On March 19, S19A lines 1356 → 1482 followed 1350 → 1478.
B's score was .801 just before the call, .612 at issue and .888
afterwards. The cue left the forecast alone, missing by .265.
Always adjusting missed by .190. This single case controls the
difference on a date with one third of the weight.

On March 31 the cue narrowly beat always adjusting. Even there the
cue could fail badly. On 2080 → 2365 the score fell from .500 to
.316, and adjusting raised the error from .234 to .324.

* Removing March 19 still favored always adjusting, .08578 vs .08836.
  It also won after omitting either other date or the largest depth
  excursion (091a tick 150373, ten cases). A [post hoc check](../../experiments/paired_plane_check.py)
  found that its advantage persisted after removing each scored row
  separately without refitting or replacing calls (.00172 to .01430).
  Pooling calls gave it a .00253 advantage.
* Repeating B alone cost .10835, predicting .5 cost .22198 and rotating
  labels one event forward within B cost .10244. The cue beat these.
  One window earlier it raised error from .13319 to .13970. That
  earlier outcome includes issue. Strictly pre-call B values averaged
  .68373. One of eight date sign flips matched or exceeded the gain
  over history. This does not test superiority over always adjusting.
* Shifting both sensor endpoints by −0.5 or +0.5 s gave cue gains
  over history of .00780 and .01724, with ten and eight case signs
  reversed. Always adjusting won both comparisons. Tightening clock
  residuals to .1 s left scores unchanged. No check changed membership.
  Truncating sensor history at decision time preserved forecasts.
* Of 68 cases, 42 were in eight depth excursions, 17 shorter calls
  in six. There, errors were .10312 history, .09860 cue and .09740
  always adjusting. Pressure only labels groups. Faults can split dives
  and simultaneous tags may share them.

## Limits and replay

The [Dryad screen](../../experiments/paired-plane-archive.md) found
no qualifying new pair. We reused Dominica Sperm Whale Project data
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 stay grouped by date. Exploratory, no fitting
or holdout. Prior direction and depth results were known. The
[first commit](https://github.com/loglapa/whales2human/commit/cf4d8b260807882be9b4573f4e2b3c0fcafbfbd2)
preceded tilt scoring. No forecast changed.

Of 245 time-compatible links, 107 failed roles, four had competing
wearer matches and 11 had other counts. Of 123 five-click links, 21
lacked a qualifying predecessor. Spacing removed 15 shorter and 19
other calls. All histories and follow-ups were available. Two dates
had at least five of each class. The replay lists all cases and errors.

Both tags agreed on shortening for all 102 comparisons. Matching
constrains gap differences, so agreement cannot independently identify
a caller. A's wearer credit and B's nonfocal mark are retrospective
proxies. Continuous paired audio, attachment, direct arrivals, echoes,
masking and response order remain unverified. Missing annotations
cannot establish silence or consecutive calls.

A separate calculation using chord lengths and elevation from atan2
matched all 68 current and prior line pairs, flags, three scores and
four unrotated errors within 8 × 10⁻¹⁴. This verifies arithmetic only.
On independent deployments, require verified callers and arrivals with
continuous audio, synchronized depth and orientation across dives.
Compare both durations within each recipient and dive phase against
a calibrated forecast that ignores duration.
