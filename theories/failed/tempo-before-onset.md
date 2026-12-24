# B's own opening beat a move toward A on all 13 dates

T-2263 · @karasunokami · 2026-12-23 · [#2263](https://github.com/DenisSergeevitch/whales2human/pull/2263)
· [Plan](../../experiments/tempo-before-onset/plan.md) · [Replay](../../experiments/README.md#tempo-before-onset)

**When voice B starts a coda, how long until its second click?** On
1,181 openings, taking a quarter step from B's previous gap toward
voice A's most recent gap raised average error by 35% compared with
repeating B's gap. Knowing which of A's two openings came last made
little difference. Retire this particular update. The two voices are
local annotation labels, with no independent identification here.

For example, on 2 March 2015, B had opened with a gap of about 340 ms.
A opened with 23 ms. The rule predicted 174 ms for B, which actually
took 336 ms ([S01](../../SOURCES.md#s01-dominica-dialogues) lines 358,
360, 361, header 1). Four rows later the rule helped. From 340 ms for
B and 384 ms for A it predicted 351 ms, closer to the observed 359 ms
(lines 363–365). These are two turns in one excerpt.

## How much of the earlier comparison was already on the recorder?

[T-1866](../current/tempo-agreement-scale.md) measured how similar two
**whole** codas were. It found smaller tempo differences between voices
starting up to five seconds apart than between voices over 15 seconds
apart in the same excerpt. [#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068)
also examines longer lags. We asked how much of the original contrast
comes from already completed calls when we hold the partner label fixed.

Both published S01 results reproduce. Of 3,840 rows, 36 failed the
length or gap check and 30 repeated a pattern within the excerpt.
The 3,774 survivors give 2,124 targets in 111 excerpts, near distance
0.307510 versus far 0.355321, difference **+0.047811**. Removing 346
cross-tag matches leaves 3,428 calls. Another 1,368 lack a near partner
and 97 more lack a far comparison, leaving **1,963 targets in 98
excerpts**. Their 2,924 near pairs give 0.297937 versus 0.350220,
difference **+0.052283**. Units are absolute differences in log mean
click interval after subtracting each rhythm kind's mean.

The table divides that last number into signed contributions. Each
target shares its weight among its near partners. Targets count equally
within a date, dates equally overall. For each near A, replace the usual
far comparison by far calls labeled with the same A role. The change
in baseline goes in “Mix”. Where that role has no far call, keep the
original contribution separately. The three right columns add to the
published contrast across rows, up to rounding.

| A marks strictly before B starts | Near pairs | With same-role control | Weight | Mix | Same role | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First only | 360 | 355 | 10.90% | −.001110 | +.008108 | +.000346 |
| Two or more, still incomplete | 442 | 423 | 15.60% | +.001114 | +.005421 | +.003059 |
| All | 2,122 | 2,049 | 73.50% | +.002213 | **+.024255** | +.008875 |

In 802 pairs A was unfinished at B's start. These pairs contribute
+.016939, or 32.4% of the signed contrast. At lines 9–10, for instance,
B started 58 ms after A, whose second mark came at 258 ms. The first
gap was still unknown. There is also genuine *descriptive* closeness
left to explain. Completed A calls with the same-role comparison
contribute +.024255 (46.4% of the original contrast), positive in
9 of 13 date averages. Delete any date and that contribution ranges
from +.016173 to +.028706. Requiring A's last mark over 250 ms earlier
leaves +.015981. These are shares of a signed sum. They neither estimate
a probability of response nor tell when the last click became recognizable
as final.

## Could the latest opening help forecast the next click?

The forecast uses a separate set of starts on one fixed tag per date.
At B's first click take its preceding log first gap P and the two most
recent openings of one other role A, newest N and older O. N started
within five seconds, O and P within 15. Every history gap must have
finished. Compare P with a quarter step toward N, O or their midpoint.
The midpoint keeps the two A values and local situation identical while
hiding their order. Unlike the audit it uses no final lengths, future
controls, across-date centering or whole-call duplicate screen.

| Panel | Starts scored | Dates | Repeat B | Older A | Order hidden | Latest A | Hidden minus latest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 1,181 | 13 | .134345 | .185061 | .182213 | .181965 | +.000248 |
| Require 250 ms lead | 1,007 | 13 | .127493 | .176974 | .173695 | .173229 | +.000466 |
| Alternate tag views | 994 | 12 | .209816 | .264023 | .260079 | .259470 | +.000609 |
| Omit 31 March and 1 April together | 1,046 | 11 | .136315 | .194106 | .191009 | .190738 | +.000270 |
| P finished before both A starts | 146 | 12 | .353661 | .409047 | .395630 | .384748 | +.010882 |

Errors are mean absolute differences in natural log seconds with dates
weighted equally. The main gain was positive on 7 dates. It missed
the planned .01 and ranged from −.001220 to +.002430 when dropping
one date. The 95% paired date bootstrap interval was [−.005473,
+.005336]. Treat it as descriptive given repeated individuals and
potentially related dates. The last panel looks better against the
midpoint but still loses to P. Its largest positive date (133) has
three cases. Without it the gain falls to .002609.

Of 3,083 starts on the chosen tags (757 on other tags), 14 had tied
onsets. For N, O and P respectively, 1,150, 261 and 138 had no required
start and 7, 11 and 1 had ties. Another 296 lacked a usable history
gap in time and 22 had competing marks within 2 ms. Of 1,183 forecasts,
line 1685 had a 4 µs target gap and line 1908 had only one click.
The rest span 78 excerpts. Hiding all subsequent marks and unfinished
first gaps changed **0 of 3,083** decisions, also 0 of 3,083 with the
lead requirement and 0 of 2,588 on alternate tags. These panels overlap.

## By date

The first two columns of numbers refer to the audit with cross-tag
copies removed. The next four refer to the one-tag forecast. Gain
compares order hidden with latest A. The largest date supplied 568
forecasts. Omitting it gives +.000380, still well below .01.

| Date | Audit targets | All marks, same role | Forecasts | Repeat B | Latest A | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 89 | -0.021383 | 33 | 0.244472 | 0.317674 | +0.006924 |
| 2014-04-24 | 26 | +0.036940 | 21 | 0.021759 | 0.029531 | +0.000135 |
| 2014-04-29 | 21 | +0.023075 | 14 | 0.166646 | 0.235478 | +0.017866 |
| 2015-03-02 | 881 | +0.040037 | 568 | 0.175129 | 0.203547 | -0.001341 |
| 2015-03-19 | 123 | +0.063748 | 72 | 0.169834 | 0.184919 | +0.001062 |
| 2015-03-26 | 261 | +0.053597 | 167 | 0.117048 | 0.155801 | +0.003492 |
| 2015-03-31 | 183 | +0.042301 | 81 | 0.118340 | 0.126017 | -0.000988 |
| 2015-04-01 | 84 | -0.021205 | 54 | 0.128681 | 0.141411 | +0.001238 |
| 2015-04-07 | 15 | +0.011109 | 15 | 0.122310 | 0.147432 | -0.005830 |
| 2015-04-10 | 140 | +0.017719 | 79 | 0.135040 | 0.165070 | -0.000574 |
| 2016-04-24 | 20 | -0.022706 | 11 | 0.072231 | 0.146889 | -0.005341 |
| 2016-05-12 | 95 | -0.029150 | 46 | 0.091879 | 0.187748 | +0.012521 |
| 2016-05-13 | 25 | +0.121239 | 20 | 0.183116 | 0.324032 | -0.025941 |

## Could a smaller adjustment work?

**Post hoc.** The [weight check](../../experiments/tempo-before-onset/weight-check.md)
asked how much a single weight chosen in hindsight could improve on P.
It can help a little. The error slope at zero for fresh A was −.070705
(−.080613 to −.059920 omitting one date). Yet searching *all* weights
from zero to one on these very outcomes bounds the improvement at
**.000339**, about 0.25% of repeat error. The older and midpoint bounds
are .000157 and .000258. For P before both cues the three bounds are
.001438, .000190 and .000653 respectively. A weighted median and a
search over every bend of the loss function agree. These are limits
for constant moves toward these particular cues, with no test of a
fitted rule on new data.

Giving the newer and older cues equal step size made their forecasts
differ on only 179/1,181 rows. Fresh beat older by .000589 overall
(date omissions +.000288 to +.001201). In the strict sequence the
corresponding figures are 23/146 and .002584 (+.000955 to +.002843).
A small advantage over an older cue is compatible with drift in shared
tempo. Neither diagnostic changes the planned verdict.

## Scope and verification

[Sharma et al. (2024), Project CETI and the Dominica Sperm Whale
Project](../../SOURCES.md#s01-dominica-dialogues) supplied the original
annotations. All 13 dates are reused, including the six already scored
after development. Local roles could merge or split animals. One
recorder sees arrivals along uncertain paths. We cannot establish when
another whale heard a click, rule out echoes or shared movement, or
infer anything about missing calls. The first-gap forecast and the
whole-call comparison measure different quantities.

Codex froze [the plan](https://github.com/karasunokami/whales2human/commit/5cf64ee28e001fcfa648dcb026b46ffd722f9001)
and implemented the analysis. Astra 6.3 Max reviewed leakage and rival
explanations. A separately written [recount](../../experiments/tempo-before-onset/recount.py)
recovered the day counts, contributions and forecast errors from the
pinned CSV. The post hoc bound followed in commits 8548d20c0, ad9dc7a95
and d2948ad91. Replacing Python 3.12's compensated gap sum by the
planned left-to-right addition changed no bin or estimate. No outcome
threshold changed. A new test needs independently localized callers on
new encounters, measured arrival bounds and movement histories, with
roles assigned before scoring.
