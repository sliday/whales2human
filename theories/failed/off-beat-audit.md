# Does an unexpected start tell us more than a busy second?

T02 · @ormeilu · [#1797](https://github.com/DenisSergeevitch/whales2human/pull/1797) · 23 December 2026 · [Plan](../../experiments/off-beat-audit/plan.md) · [Replay](../../experiments/README.md#off-beat-audit)

**Retire this extra timing predictor.** Knowing how many codas other voices began in the previous second improved the forecast of the tagged whale's next start by **0.05017 nats per start**. Knowing that one broke its recent rhythm then cost **0.00064**. We also checked which of the starts behind the [earlier result](../current/off-beat-join.md) had a second tag checking for missed calls. **None of the 91 forward or 73 reverse cases did.**

This exploratory audit reuses all 14 dates. Shared activity, anticipation, mutual responses and missing marks remain possible. A busy second can itself include an acoustic cue.

## What was the second tag checking?

Suppose the tagged whale B starts a loud coda. Another voice A may be harder to mark immediately afterwards. Missing those starts could make it look as if A usually goes first. In [#1336](../current/off-beat-join.md), a second tag supplied reference calls to look for around B's starts. We reproduced the detections and linked each probe back to the actual recipient and cue lines in the timing analysis.

| Reference on the second tag | Mark found before B | Mark found after B |
| --- | ---: | ---: |
| Any role | 52/56 | 51/63 |
| Its wearer | 28/28 | 27/29 |
| Its wearer, off beat on its own tag | 7/7 | 4/4 |
| Same off-beat cue and B event as in the main comparison, allowing any reference | 0/91 | 0/73 |

Last row denominators are exposed B events, not probes. Two B events contribute on both sides. “Found” allows any other-voice mark within 50 ms. In all 11 off-beat wearer probes there was also an off-beat mark. Even this agreement cannot establish caller identity. Requiring a unique match with similar gaps and agreement on the label left zero common cases. Shifting each fitted clock either way by its largest residual left both intersections empty.

Why the gap? Matching between tags helps the masking check. In the timing analysis, a matching coda with wearer credit instead triggers a duplicate flag and can censor an entire interval. Among the 56 and 63 probes, 41 and 40 touched a flagged B start. Also, only three dates supplied clocks. They had just 9 forward and 4 reverse events in the main sample. The most influential date, 2 March 2015, supplied 47 and 28 and had no such check.

For example, S19A line 2708 on sw091b had an off-beat counterpart at 2617 before B's 2618 on sw091a. That B start did not enter the model. The same tag's 2606 before 2607 did enter. **Post hoc**, ignoring the cue entirely, the probes concerned 54 distinct B starts before and 62 after. Only line 3562 appeared anywhere among the 959 modeled starts, opposite a missed mark at reference line 3656. It was in neither exposed group.

The published 52/56 and 51/63 still describe those probes. Using that difference to rule out masking in the off-beat comparison assumes similar detection across exchanges, roles and activity levels. The data do not establish that assumption. Zero overlap does not establish a masking effect either.

## Could travel time distinguish a reaction from shared timing?

For opposite wearer credits X and Y on both tags, subtract the second tag's Y−X lag from the first tag's and halve it. Constant clock offset cancels. Under direct travel, negligible own-tag paths and nearly unchanged separation, that estimates travel time. The sign of the mean lag gives the earlier source under those assumptions. We used matched gap patterns only for this retrospective diagnostic, never to recognize a forecast cue.

| Date, tags a/b | Clock matches | Directed calls | Pairs within 10 s | Earlier off beat | Apparent travel, ms | Range vs 2r, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29, sw119 | 73 | 22 | 6 | 4 | 0.30 to 0.60 | 0.30 vs 35.97 |
| 2015-03-31, sw090 | 176 | 78 | 2 | 0 | 0.05 to 0.25 | 0.20 vs 7.64 |
| 2015-04-01, sw091 | 60 | 52 | 65 | 10 | −0.30 to 2.60 | 2.90 vs 6.02 |

The 73 pairs reuse calls. Removing April 1 leaves eight. **Zero dates cleared the planned stress test, two required.** Fitted drift over 10 s was at most 0.062 ms. The maximum absolute alignment residual r also includes path variation and marking error. Treating it as a possible error of either offset is conservative and may absorb real variation. It is not a measured bound on clock noise. Even at perfect alignment most of the apparent range comes from one date. Negative travel illustrates the limits of the path model. See [#979](../current/own-tag-reply.md), [#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) and the [voice check](../current/pair-voice.md).

## What predicted B's next marked start?

We kept [#1336's risk sets](../../experiments/off-beat/plan.md). Of 3,933 rows, 457 carried duplicate flags. There were 1,002 eligible intervals after a B coda, 959 ending in another marked B start and 43 censored. Compare B at each start with the same tag at equal elapsed time after other codas. The reduced model uses B's own rhythm, recent B and earlier A activity and upcoming beats projected from A's prior starts. Add the count of other starts in the last second, then an indicator for an unexpected one. A is off beat if it misses both one and two repeats of its last period by over half a second.

At each comparison time we use strictly earlier starts. S19A lines 2983 and 3001 tie B at 2982 and 3000 exactly, leaving 89 prior exposures from the original 91. Truncating to prior starts and deleting click measurements preserved features at all 959 events with B's interval fixed. Roles and first-click labels are assumed available at onset. That assumption and the retrospective interval selection limit this to a conditional annotation score.

| Date held out | B starts | Recent count gain | Extra off-beat gain | Displaced label gain |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | +0.07194 | +0.00003 | -0.00015 |
| 2014-04-24 | 23 | -0.04076 | -0.00127 | -0.00228 |
| 2014-04-29 | 2 | -0.00224 | -0.00020 | +0.00007 |
| 2015-03-02 | 378 | +0.06153 | -0.00006 | -0.00092 |
| 2015-03-19 | 60 | +0.01250 | -0.00281 | -0.00088 |
| 2015-03-26 | 184 | +0.02570 | -0.00160 | -0.00028 |
| 2015-03-31 | 59 | +0.00624 | +0.00033 | -0.00006 |
| 2015-04-01 | 21 | +0.17985 | +0.00070 | -0.00255 |
| 2015-04-07 | 13 | +0.12063 | +0.00151 | -0.00223 |
| 2015-04-10 | 67 | +0.03709 | -0.00156 | -0.00020 |
| 2016-04-12 | 40 | +0.08520 | +0.00048 | +0.00032 |
| 2016-04-24 | 6 | +0.02487 | +0.00005 | -0.00537 |
| 2016-05-12 | 18 | +0.05006 | +0.00102 | -0.00351 |
| 2016-05-13 | 15 | +0.16100 | -0.00616 | -0.00394 |
| All | 959 | +0.05017 | −0.00064 | −0.00079 |
| Refit without 2015-03-02 | 581 | +0.04028 | −0.00363 | −0.00165 |

Gains are mean differences in held-date log probability per start, in nats. Higher is better. The last two columns both compare with the count model. Moving the off-beat labels one start forward within each role keeps all start times and counts fixed. This control wraps around and is diagnostic only. The real label narrowly beat that control overall, lost without March 2, improved just 7/14 dates and missed the positive pooled and deletion criteria. There were 476 improvements, 473 losses and 10 ties. On March 26 line 1572 gained 0.0740 while 1575 lost 0.0495. The dates are few, unbalanced and share wearers. Treat the date spread and deletion as sensitivity checks.

**Post hoc**, adding only the off-beat indicator to the reduced model gained 0.01609, or 0.00783 without March 2. This helps explain why [#1336](../../experiments/off-beat/results/score.txt) could gain 0.01761 against its own baseline. That comparison did not give the baseline the latest onset count. Its other features and window edges also differ. This audit leaves the reported association intact. It does not show that the animals share a simple beat or that the listener reacted.

## Limits and replay

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supply dates. [Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment) supply retagged Dominica Sperm Whale Project annotations from Gero and colleagues. All views of each date stayed together. No new encounter, raw audio, movement or independent attachment check. A local role may cover multiple whales. Competing peaks, echoes, clipping, missed starts and [shallow gaps](../current/deaf-surface.md) remain unresolved. Neither an unmarked interval nor detection on a tag establishes what a whale heard.

[Plan commit](https://github.com/ormeilu/whales2human/commit/aa376479dcc8347ba861442e868b32f36880cf5d) · [Pre-score details](https://github.com/ormeilu/whales2human/commit/cd65f37c9b4cd8c8eaadf195aa896581c2f73963) · [First implementation](https://github.com/ormeilu/whales2human/commit/53c8049746b080e0aa419af204ad6ffbd9d884c7) · [Later diagnostics](https://github.com/ormeilu/whales2human/commit/f2d76d649c549324aa70bff6b11df63c92360563). Codex designed and ran the audit and wrote a separate [Decimal and BFGS reconstruction](../../experiments/off-beat-audit/check.py). It matched every exposed pair of lines, the empty intersections, all 73 travel estimates and all five log scores per event within 2 × 10⁻⁸ on this run. Same author and recordings.

Next test on new encounters should verify the actual scored starts on both tags with continuous audio, independent caller and attachment checks, prior movement and a calibrated clock. Look for B's timing relative to its own beat to follow changes in arrival rather than emission when propagation varies beyond uncertainty. Check detection in both directions within those exchanges.
