# T-49 · Do two whales move toward the same depth after five fast clicks?

**Inconclusive.** On three Dominica dates, adding half a metre of
predicted closure after a fast opening saved 2.4 cm of mean absolute
error against recent history. The entire advantage depends on one
fast opening. On that occasion almost all the closure came from the
tag provisionally assigned to the caller, which was already rising.

## The opening that changes the answer

On 19 March 2015, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
rows **1350/1501** have five clicks in about 328 ms on each tag.
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14)
counted a false alarm here for a new descent.
[#41](https://github.com/DenisSergeevitch/whales2human/pull/41) studies
the steadiness of one wearer’s movement. Our target requires both tags.
Two seconds after first arrival on each, predict how much their
absolute depth difference will shrink in the next five seconds.

| [Jacobs et al. tag](../../SOURCES.md#s06-depth-and-posture) | 5 s before click one | Click one | Decision | 5 s later |
| --- | ---: | ---: | ---: | ---: |
| 078a · possible caller | 4.158 m | 3.259 m | 2.756 m | 1.398 m |
| 078c · possible listener | 3.436 m | 1.207 m | 0.487 m | 0.498 m |
| Absolute difference | 0.723 m | 2.052 m | 2.268 m | 0.900 m |

The gap increased through the decision. It then shrank 1.368 m in the
forecast window, **1.358 m from the first tag** and 0.010 m from
the other. The first tag continued a rise visible before click one.
A centimetre near the surface is hard to interpret. Neither a decrease
in the gap nor an apparent two-tag match establishes a listener response.
Horizontal separation is unknown.

## What tempo added

The [original plan](../../experiments/convergence-plan.md) fixes the
fast threshold at **under 500 ms** from first to fifth click as in
[W02](../../discoveries/dive.md). At decision time the forecast uses
earlier motion and annotated activity on **both** tags. It adds 0.5 m
of closure only for fast openings and never predicts a negative gap.
Smaller absolute errors are better. Each date has equal weight.

| Date | Fast / all | Gap shrank, fast | Gap shrank, slower | History error | With tempo | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 9 / 35 | 8/9 | 11/26 | 0.420 m | 0.430 m | −0.010 m |
| 19 Mar 2015 | 1 / 4 | 1/1 | 2/3 | 1.082 m | 0.957 m | +0.125 m |
| 31 Mar 2015 | 25 / 88 | 7/25 | 27/63 | 0.511 m | 0.555 m | −0.044 m |
| Equal-date score | 35 / 127 | 16/35 | 40/92 | **0.670960 m** | **0.647206 m** | **+0.023753 m** |

The correction helped 11 fast cases, tied 4 and hurt 20. The 92 slower
forecasts stayed fixed. For example, in 2115/2400 both tags were going
down. Their gap widened by 1.139 m. History predicted widening by
0.156 m and the cue turned that into a prediction of 0.344 m closure.
In 1350/1501 the change from −0.022 m to +0.478 m saved the full 0.5 m.
Dividing this one saving by four forecasts explains the positive day.

The gain missed the 0.05 m minimum. It was +0.040728 m
without April, **−0.026870 m without 19 March**, +0.057402 m without
31 March. Four of eight whole-date sign flips did at least as well.
Only three of 18 fixed five-minute blocks on the first tag contained
both tempos, allowing 16 labels to move. Rotating tempo within each
block matched or beat the gain in **38/140** combinations (0.271,
planned maximum 0.05). These diagnostics preserve clustering but
provide little resolution with three dates. No withheld dates, new
encounters or independent replication enter this comparison.

| Restriction or timing check | Cases (fast) | Error without tempo | Error with tempo | Saving |
| --- | ---: | ---: | ---: | ---: |
| No other marked series during first 2 s | 94 (30) | 0.711 | 0.676 | +0.035 |
| One focal label, other non-focal | 53 (15) | 0.781 | 0.723 | +0.058 |
| Gap did not shrink over 5 s before first click | 76 (23) | 0.672 | 0.593 | +0.078 |
| Right sensor 0.2 s earlier | 127 (35) | 0.656 | 0.634 | +0.023 |
| Right sensor 0.2 s later | 127 (35) | 0.674 | 0.651 | +0.023 |
| Control using the same cue for a window 10 s earlier | 127 (35) | 0.557 | 0.604 | −0.047 |

All errors and savings are in metres, rounded separately. On all 127,
adding 0.5 m regardless of tempo gave 0.673672 m error. Holding the
gap fixed gave 0.578889 m. Continuing each tag's last five seconds of
motion separately gave **0.445361 m**, beating the planned cue model.

## Which wearer moved?

We [specified two follow-up checks](../../experiments/convergence-checks.md)
after seeing that comparison. Applying the same fast adjustment to
linear motion lowered its error to 0.426113 m. The saving was +0.019248 m,
again reversing without 19 March (−0.033629 m). The other two date
deletions gave +0.027629 and +0.063742 m in chronological order.

In the 53 pairs with one focal label, April contributed **no** fast
openings in 13 cases. On 19 March the same success became one of just
two cases (+0.250 m for either model). On 31 March the 14 fast cases
out of 38 gave a daily saving of −0.077 m over history and −0.100 m
over linear motion. Among these 15 fast openings the gap was already
shrinking between first arrival and decision in three. It shrank after
decision in five. Depth order was unchanged between endpoints in all
15. In the five that closed, the focal tag moved in the direction of
the other tag's starting depth twice and the non-focal tag four times.
Both improvements (+0.058 and +0.050 m on this subset) still depend
on 1350/1501.

## How the paired sample was built

Use the seven [development dates](../../experiments/README.md#which-recordings-count)
only. Of 3,030 annotated series with 17,053 marks, 2,686 had four
initial gaps each ≥15 ms spanning ≤2 s in total. Matching those gaps
within 1 ms each across same-day tags gave 267 links. Four on 078b/c
lacked a five-link timing anchor. On the three remaining pairs all
links fell in the unique most frequent rounded second of the right
minus left arrival offset. None shared a row or disagreed on tempo.
Moving each bin by ±1 through ±10 s retained zero. Selecting the peak
favors the observed alignment. This checks linkage only.

| Pair | Links | First-to-last offset change | Conflicting click | Short history | Within 6 s of previous decision | Retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 70 | −14.7 ms in 42 min | 1 | 12 | 22 | 35 |
| 078a/c | 11 | +56.1 ms in 153 s | 5 | 0 | 2 | 4 |
| 090a/b | 182 | +159.0 ms in 7.95 h | 22 | 0 | 72 | 88 |

Reject any other marked click within 2 ms of the five through decision
or a similar opening on that tag starting within 1 s (≤2 ms per gap).
No extra losses to the copy rule, nonfinite samples or short follow-up.
Count each opening once and space decisions on both tags. Among retained
links, no two views have identical four-gap vectors but 68 differ by
under 0.1 ms throughout. Annotation copying, interleaving and echoes
remain possible. The offsets combine clock differences and changing
travel paths. We use each tag's local arrival on each occasion, so
these are approximately aligned depths. The ±0.2 s checks cannot
calibrate the clocks. Matching across the day is retrospective.

Following [#21](https://github.com/DenisSergeevitch/whales2human/pull/21),
we assign **no direction** in the primary test. Role 1 appears twice
in 15 pairs, once in 54 and never in 58. A third whale could be calling.
As in [#30](https://github.com/DenisSergeevitch/whales2human/pull/30),
we checked [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
by tag, onset and four gaps at S01 precision. Of 254 views, 250 matched
uniquely and agreed on the focal flag, four were missing. The 53 pairs
with exactly one corroborated focal and one corroborated non-focal
view are a sensitivity check on overlapping annotations. Hearing,
direct paths and individual identities remain unverified.

## Recount and next test

The [replay](../../experiments/README.md#vertical-gap) shows every forecast
by S01 line (header 1). Use 10 Hz indices rounded down,
trailing ten-sample medians, depth floored at zero and W02 release
buffers. Require finite coverage from 200 s before decision through
6 s after, with 11 extra earlier samples for medians and clock checks.
For each forecast search back 10 to 180 s in 5 s steps. Compare the
35 earlier states using both depths, two consecutive five-second
speeds per tag, pitches, starts in the ten seconds before onset and
absolute depth difference. Use the median subsequent five-second
closure among the five nearest states with [fixed scales](../../experiments/convergence-plan.md).
All five outcomes finish before the forecast. Other calls may occur in
these windows. An empty annotation interval cannot establish silence.

A second implementation used a k-d tree on four gaps with maximum
absolute difference as the distance,
decimal onsets, a sorted click index and scalar medians. It recovered
all 127 pairs, predictions to eight decimals and the 38/140 rotation
count. To check the pivotal example directly, take pressure medians at
zero-based decision indices **32137** on 078a and **7469** on 078c
and again 50 samples later. Each median includes its index and the
preceding nine samples. Subtract the two absolute gaps.

A decisive next test needs fresh synchronized tag pairs, independent
caller assignments, and both tempos within comparable activity on
several dates. Freeze the linear comparison before scoring. Measure
the recipient's own motion toward the caller's depth separately, so
a caller continuing its rise cannot supply a listener effect.

## Surface floor and sample-bracketing audit (#2062)

The planned [audit](../../experiments/pair-depth-boundary-plan.md) rechecked all 127 retained pairs across the same three dates, without treating either tag as a known caller or recipient. In one 31 March pair (S01 lines 2151/2436; tags 090a/090b), the stored endpoint measurements move from 5.734/4.653 m to 0.102/−1.020 m. The unclipped absolute gap grows by 0.041 m; applying the T-49 zero floor changes this to 0.979 m of apparent closure. The floor therefore reverses the measured sign in 1 of 127 pairs. The exact symmetric decomposition assigns the unclipped change +1.081 m to the first tag and −1.122 m to the second; after flooring it is +1.081 and −0.102 m.

Across all 25 offset combinations, unclipped gap-change signs varied in 26/127 pairs and floored signs in 25/127; unclipped A/B contribution signs varied in 12/9 pairs and floored A/B signs in 12/10. Floor clipping changed gap sign in 20 configurations of one pair, and B-share sign in five configurations of that pair; it never changed A-share sign. In 2151/2436, unclipped gap change ranged −0.089 to +0.047 m (5/25 offsets positive), while all 25 floored changes were positive. The raw B share was negative at all 25 offsets (−1.465 to −0.698 m). The floored B share was negative in 20 and zero in five offsets (−0.322 to 0 m). In 1350/1501, gap change stayed positive across all 25 offsets, but the raw and floored B shares took both signs. Signs use ±1e−12 m as the zero band. These are sample-bracketing sensitivities, not accuracy bounds. Processed 10 Hz traces provide no independent higher-rate truth. The test uses examined recordings and establishes no source, hearing, recipient or causal response. The [independent arithmetic check](../../experiments/pair_depth_boundary_check.py) recomputed unclipped and floored values across all offsets.

### Review recount of the nominal and bracketing results

The nominal calculation and floored offset grid were scored first. The expanded raw and floored grid, zero band and floor-induced sign counts were specified after those scores. The [dated plan note](../../experiments/pair-depth-boundary-plan.md#after-scoring-changes-2026-12-23-documented-after-review-2026-12-24) records the chronology and the 078c checksum correction. The following [review recount](https://github.com/DenisSergeevitch/whales2human/pull/2062#pullrequestreview-6490014626) uses the same 127 pairs and processed samples.

Each sign triple gives positive, zero and negative counts. The middle dot separates the raw and floored triples. Means are in metres in the same raw/floored order. Counts in the final row pool pairs, and means in that row weight dates equally.

| Date | Pairs | Gap signs | A-share signs | B-share signs | Mean gap | Mean A share | Mean B share |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: |
| 2014-04-29 | 35 | 19/0/16 · 19/0/16 | 26/0/9 · 26/0/9 | 8/1/26 · 8/1/26 | −0.015 / −0.015 | +0.451 / +0.451 | −0.465 / −0.465 |
| 2015-03-19 | 4 | 3/0/1 · 3/0/1 | 1/0/3 · 1/0/3 | 3/0/1 · 3/0/1 | +0.431 / +0.431 | −0.031 / −0.031 | +0.463 / +0.463 |
| 2015-03-31 | 88 | 33/0/55 · 34/0/54 | 36/2/50 · 36/2/50 | 47/0/41 · 47/0/41 | −0.087 / −0.076 | +0.102 / +0.102 | −0.189 / −0.178 |
| All dates | 127 | 55/0/72 · 56/0/71 | 63/2/62 · 63/2/62 | 58/1/68 · 58/1/68 | +0.110 / +0.114 | +0.174 / +0.174 | −0.064 / −0.060 |

Leaving out 19 March, the date with four pairs, reverses the equal-date mean gap change. The original replay's omission output pools the remaining pairs. The final column gives that comparison.

| Date omitted | Equal-date gap | Equal-date A share | Equal-date B share | Pair-pooled gap |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | +0.172 / +0.178 | +0.035 / +0.035 | +0.137 / +0.143 | −0.065 / −0.054 |
| 2015-03-19 | −0.051 / −0.045 | +0.276 / +0.276 | −0.327 / −0.322 | −0.067 / −0.058 |
| 2015-03-31 | +0.208 / +0.208 | +0.210 / +0.210 | −0.001 / −0.001 | +0.031 / +0.031 |

For the date-level worst case, apply the same A/B offset configuration to all pairs on a date, then take the lowest date mean across the 25 configurations. The corresponding maxima and the interval across individual pairs and configurations show the scale of this sensitivity. All values are in metres.

| Date | Raw mean range | Floored mean range | Raw individual range | Floored individual range |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | −0.039 to +0.007 | −0.039 to +0.007 | −1.426 to +0.883 | −1.426 to +0.883 |
| 2015-03-19 | +0.405 to +0.459 | +0.405 to +0.459 | −1.355 to +1.496 | −1.355 to +1.496 |
| 2015-03-31 | −0.090 to −0.083 | −0.080 to −0.070 | −1.515 to +1.178 | −1.515 to +1.191 |

With the pinned S01/S06/S19A input directory, run the [replay and independent checker](../../experiments/README.md#paired-depth-boundary-audit-2062). The checker rebuilds the depth medians, all six outcomes per configuration, and the date summaries. Keep its pairwise inputs and outputs private.

[Follow-up T-2571](../failed/gap-listener.md) kept both forecasts fixed
on the 53 pairs with one corroborated focal label. Replacing only the
possible listener's next depth with its current depth still saved
5.26 cm against history, compared with 5.78 cm on the original outcomes.
The single fast opening on 19 March earned full credit either way.
