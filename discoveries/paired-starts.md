# W03 · Two voices change before the second click

Two voices had been making fairly even five-click patterns. After a pause, both began a different pattern with two long gaps followed by two short ones. **How much of the first new call could the other whale have heard before starting?**

## Put the sounds on one clock

Set the first arrival of the earlier call to zero. A negative margin means the later call had started before click two of the earlier call reached the recorder.

| Encounter | Later voice starts | Earlier voice's second click | Margin |
| --- | ---: | ---: | ---: |
| 26 March 2015 · rows 1917/1918 | 139.0 ms | 254.5 ms | −115.5 ms |
| 20 May 2018 · A6/b6 | 194.6 ms | 271.6 ms | −77.0 ms |
| 26 March 2015 · rows 1784/1785 | 235.8 ms | 284.5 ms | −48.7 ms |

If both signals followed direct paths and were assigned correctly, a response to click two cannot reach a recorder before click two itself. The route from the first whale via the second to the recorder is at least as long as the direct path. That excludes waiting for the first new gap to finish. It leaves room for hearing the first click, noticing an overdue click, following a shared beat or reacting to the same event. The [overdue-click audit](../theories/current/overdue.md) bounds the time available under one such rule.

The letters refer to local acoustic tracks. In May the original worksheet grouped several interleaved calls under one role. Our reading of the pressure recording separates two tracks. The third pair in the table has weaker evidence for who produced the calls. The recorder's arrival order alone cannot identify a leader.

## Could the later voice still change its second click?

At rows 1917/1918 the later voice's previous first gap was 95.25 ms.
The earlier voice's second click arrived 115.49 ms after the later
voice started. With stable direct paths, that cue was **20.24 ms too
late** to interrupt an exact repeat of the previous beat. Allowing the
longest gap in that opening leaves 6.39 ms. The actual schedule and
source identities are uncertain.

The [timing and waveform check](../theories/failed/inside-opening.md#reconstructing-may)
in [#233](https://github.com/DenisSergeevitch/whales2human/pull/233) keeps the three original margins above. Reassigning the ten
arrivals while requiring both five-click rhythms can reverse the order
at 1784/1785. None of the qualifying assignments reversed it at
1917/1918 or in the May audio reconstruction. The broader
[next-click forecast](../theories/failed/inside-opening.md) failed.

## How often did both change?

We found 19 opportunities in five recordings. Select adjacent starts from different roles no more than 1.5 s apart. Each role's previous call must have finished before both starts, begun within 16 s of its own next start and opened with five regular clicks. Require at least two recorded clicks in each new call.

- **Regular opening.** The first five clicks span 360–600 ms. The longest of those four gaps is at most 1.5 times the shortest. Extra clicks are allowed.
- **Split five.** Exactly five clicks. Each of the first two gaps lasts 200–320 ms and each of the last two 100–200 ms. The opening pair takes at least 1.4 times as long as the closing pair.

Within 250 ms, **3 of 4** pairs both changed to split fives. Farther apart, **0 of 15** did. Sliding the outcomes cyclically against start offsets within each recording gives 0.98 joint changes on average in the closer group. Four of 252 rotation combinations reach three. These histories overlap and the observations helped shape the rule.

The close exception was rows 1796/1797. Widen the boundary to 300 ms and the result becomes **3 of 8**. An unchanged pair starts just 250.6 ms apart. This is an exploratory association after hearing both starts. It does not predict whether the other whale will enter. A [robustness quantification](paired-starts-robustness.md) (T-221, [PR #221](https://github.com/DenisSergeevitch/whales2human/pull/221)) finds the largest joint lag is 235.8 ms. The exact 3/4 vs 0/15 split holds at 240 ms and 250 ms. Wider cutoffs keep all three joint events near and dilute the near fraction. The association rests on two dates and three events (dropping 2015-03-26 leaves 1/1), and five pair-pairs share a call.

[A retagged history audit](../experiments/w03-history-audit/README.md) retained
both March 26 changes and margins despite different prior boundaries.
S19A rows 1753, 1882 and 1883 contain 15, 11 and 10 clicks, with internal
pauses of about 0.5–0.7 s. Neither pair follows two five-click calls there.
The gate tests the first four gaps, so it samples earlier clicks in these
histories than in S01. Passing both gates does not confirm the same prior
rhythm twice. In the
tagged sample, both native tables give 2/3 near versus 0/10 farther, with one
farther non-joint pair replaced by another. The tables share recordings.

## What does the second start add at 250 ms?

A pause in the earlier voice alone correctly classifies **18 of the 19 selected pairs**.
Adding the second start corrects one error. **No date supplies a comparison
that isolates this gain.**

Set the clock to zero at the earlier start (A). At 250 ms, ask whether A's
second marked click is still pending and whether B has started. The table
gives B's start as `lag_ms` and A's second click as `lag_ms - margin_ms`.
A click exactly at the deadline counts as arrived. The outcome is whether
both calls ultimately meet the split-five definition.

| At 250 ms | B started | B still pending |
| --- | ---: | ---: |
| A's second click pending | 3 joint / 3 | 0 / 1 |
| A's second click arrived | 0 / 1 | 0 / 14 |

Always predicting no joint change misses three. Using B's start alone
misses 1796/1797 (A's second click at 131.5 ms, B at 160.4 ms). Using A's
pause alone misses 1297/1298 (275.1 ms, 864.2 ms). Requiring both cues
classifies 19/19, but a long first gap is already part of the target.

| Date | Pairs | A still waiting | Of those, B started | Joint | Errors saved over A alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-19 | 2 | 1 | 0 | 0 | 1 |
| 2015-03-26 | 10 | 2 | 2 | 2 | 0 |
| 2015-03-31 | 1 | 0 | 0 | 0 | 0 |
| 2018-05-20 | 6 | 1 | 1 | 1 | 0 |

Without 19 March, A alone and the combined rule both score 17/17.
Among four waiting pairs there are four ways to place the three joint
labels. Fixing the daily totals leaves **one**. A within-date shuffle
cannot test the gain. This is a lack of comparable cases.

The combined rule fits all rows only from 235.8 ms inclusive (B starts
in 1784/1785) until 254.4916 ms exclusive (A clicks again in 1917/1918).
Those are table values. Moving the deadline just 5 ms later loses a hit.
This checks the deadline, keeping the marks fixed.

[Plan](../experiments/w03-landmark-plan.md) · [Recount](../experiments/w03_landmark.py).
This exploratory check reuses all 13 [S01](../SOURCES.md#s01-dominica-dialogues)
and six [S04](../SOURCES.md#s04-may-recordings) pairs in the published
[table](../experiments/paired-starts.csv), including shared calls across
pairs. It excludes the additional S01 opportunity in the [public-label
recount](#public-label-population-check).
The roles and eligibility come from completed annotations. It establishes
neither online detection nor a listener response. The extra value of B
remains unresolved. Seek independent dates with both B states while A is
waiting, with separately verified sources and complete coverage through
the deadline. Keep 250 ms fixed and test B against A alone within date.

### Does B help when the earlier rhythm can vary?

**The only hit on the six later dates has tied starts.** The 250 ms rule
flagged 24 of 172 pairs. One flag was correct, 23 were false alarms and
eight of nine joint outcomes were missed. The 19/19 result above does
not carry over to this broader sample.

This [follow-up plan](https://github.com/ctre10k/whales2human/blob/f2e47ddcd0a422a3fda0448bd9c324ea9c5dc6ef/experiments/w03-landmark-plan.md)
uses [S01](../SOURCES.md#s01-dominica-dialogues) only. It relaxes the
regular-prior-rhythm requirement, so the outcome is now two split fives,
even if a voice was already using that rhythm. This is a different sample
and target. We rebuilt [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258)
from 3,840 annotated calls in 219 recordings. Of 907 eligible pairs,
40 matched earlier tag views. The remaining 867 pairs cover 1,658 distinct
call rows in 107 recordings on 13 dates. Both periods were already studied.

**Hold A's pause fixed.** Among pairs with no second A mark by 250 ms,
compare the joint rate with and without a B start by then. Counts pool
pairs. The difference gives equal weight to each date with both groups.
The range drops one such date at a time. Values are percentage points.

| Sample | Joint / B started | Joint / B pending | Comparable dates | Mean difference | Omit one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 17/162 | 12/350 | 6/7 | +4.91 | +2.77 to +5.89 |
| Without 2 March 2015 | 6/88 | 2/159 | 5/6 | +3.97 | +1.05 to +4.96 |
| Later, already scored | 1/24 | 2/36 | 4/6 | −6.46 | −11.11 to +2.50 |

The planned positive difference failed on the later dates. On 1 April
2015 and 12 May 2016 both rates were zero. On 10 April 2015 the contrast
was 1/8 versus 1/20. On 13 May 2016 it was 0/1 versus 1/3. Dropping that
small last date changes the sign. On 7 April 2015 and 24 April 2016 no
pair had A waiting. Those dates still count in the error totals.

| All eligible pairs | Always no | A waiting | B started | Both |
| --- | ---: | ---: | ---: | ---: |
| Development errors / 695 | 41 | 495 | 225 | 169 |
| Later errors / 172 | 9 | 63 | 79 | 31 |

Adding B to the pause rule removes 34 false alarms but costs two hits
on the later dates. With the CSV header counted as row 1, pairs 3022/3023
and 3810/3811 are joint outcomes where B starts at 331 and 504.1 ms.
Always predicting no joint outcome makes fewer errors at the cost of
missing every joint pair.

**Post hoc timing check.** The one true alert, rows 3020/3021 on 10 April
2015, has equal recorded starts. Both first gaps exceed 250 ms, so either
role order gives a hit. The marks cannot tell us which voice led. Five
pairs have equal starts, three in the later period. Excluding those three
after duplicate removal, without re-pairing neighbours, leaves zero hits
in 22 alerts and eight missed joint outcomes in 169 pairs. The date mean
is −9.58 points. The planned count above keeps the ties.

These are retrospective roles and shared calls. The result cannot isolate a
listener response or establish a reversed effect. A useful next comparison
would keep verified first arrivals and both B states on new dates, separating
tied starts before scoring. [Replay](../experiments/README.md#paired-starts).

## Voice check

A [later check](../experiments/w03-voices-plan.md) compared the pulse interval (IPI) of the two voices in the two decisive March pairs. A reflection from the surface or seabed would repeat the same clicks: same IPI and nearly the same gaps.

| Pair | IPI earlier / later | Difference | Largest gap difference | Planned reading |
| --- | --- | ---: | ---: | --- |
| Rows 1784/1785 | 2.96 / 3.31 ms | 0.35 ms | 30 ms | Distinct by the planned rule. The later voice is close to the tag wearer, FORK (3.32 ms). The earlier row's median rests on three clicks near 2.95 ms; its two other click values (7.57 and 7.83 ms) are measurement outliers |
| Rows 1917/1918 | 3.28 / 3.38 ms | 0.09 ms | 40 ms | Ambiguous: below the 0.10 ms rule, though the click ranges 3.283–3.292 and 3.358–3.417 ms do not overlap |

**Neither pair meets the specified echo criterion** (same voice and every gap within 2 ms). Their gap patterns differ by 30–40 ms, which rules out a simple delayed copy under matching click marks. It cannot eliminate every alternative assignment of these clicks to sources. For 1917/1918, IPI cannot say whether the two sources were two whales of similar size. Its five clicks interleave with the other call's, which one whale making one click at a time is unlikely to produce. Under the frozen rule the voice check leaves the premise **unresolved** for that pair. For the May 2018 pair, S19A has no IPI. A [pre-registered attempt](../experiments/w03-voices-may-plan.md) to measure it from the audio failed on its own terms. The waveform method matched the annotators' IPI on only 32 of 74 isolated calls (70 % required). The pair could not be located uniquely, because 14,937 candidate trains at six start times fit its timing. That pair stays unchecked, and this failed validation limits any voice claim for May 2018. [Replay](../experiments/README.md#w03-voice-check).

*Exploratory ordinal sensitivity, 2026-12-23, corrected after scoring on 2026-12-24 ([plan](../experiments/w03-ipi-ordinal-plan.md), [replay](../experiments/README.md#w03-voice-check), [#1912](https://github.com/DenisSergeevitch/whales2human/pull/1912), [grid review](https://github.com/DenisSergeevitch/whales2human/pull/1912#pullrequestreview-6488391911)).* Across 19 opportunities, 12 S01 pairs had both S19A rows and seven abstained (one unmatched S01 coda and six May pairs without S19A IPI). Restoring the 120 kHz pulse grid before computing medians corrects the previous count of three changes. Of 138 eligible single-entry removals, two change a class, both from ambiguous to distinct for 1917/1918 after deletion of row 1918 ordinal 4 or 5. With ordinal 3 removed, the median difference is exactly 0.10 ms (406/120 minus 394/120 ms). The strict rule requires a difference greater than 0.10 ms. The post-hoc filter requiring both S01 and S19A `nClicks` to agree retains 10 scored pairs, with nine distinct and one ambiguous at baseline. The same two transitions occur in 101 eligible deletions, and both decisive pairs remain. The seven original abstentions remain. The filter removes 1912/1913 and 1913/1914, whose mixed readings may reflect annotation artifacts. The other mixed pairs, 1904/1905 and 1911/1912, also receive no voice interpretation.

| March pair | Median difference after any one eligible deletion | Ordinals with the most leverage |
| --- | ---: | --- |
| 1784/1785 | 0.34–1.95 ms | Removing ordinal 1, 3 or 5 individually from row 1784 shifts its median from 2.96 to 5.26 ms. All ten comparisons remain distinct under the class rule. |
| 1917/1918 | 0.0875–0.1042 ms | Removing ordinal 3 from row 1918 reaches the 0.10 ms boundary and leaves the pair ambiguous. Removing ordinal 4 or 5 reaches 0.1042 ms, which clears it. |

For 1784/1785 the class survives deletion even though the median can shift substantially. The frozen requirement that both decisive pairs start distinct failed at baseline. Voice identity remains unresolved for W03, including the May pair. No progress-bar check moves.

### Does the short-lag pattern survive without the cutoff?

*Exploratory sensitivity check, 2026-12-21, [plan](../experiments/w03-lag-plan.md) committed before running. Same 19 opportunities, so this tests robustness, not replication.*

- **Without a cutoff.** Across all 48 pairings of a joint change with a non-change, the joint change had the shorter lag in 46 (AUC 46/48 = 0.958). Both exceptions involve the unchanged rows 1796/1797 (160.4 ms), which started sooner than A6/b6 (194.6 ms) and rows 1784/1785 (235.8 ms).
- **Within recordings.** Keeping each recording's number of joint changes fixed, 2 of 126 reassignments score as well (exact one-sided p = 0.016). Dropping any one of the five recordings leaves AUC between 0.900 and 1.000. The planned failure conditions (p ≥ 0.05 or any AUC < 0.75) were not met.
- **The margin is not extra evidence.** Margin is lag minus the earlier call's first gap. The three split-five openings had first gaps of 254–284 ms, the other earlier calls mostly 105–138 ms (one 275 ms, at a 864 ms lag). Given a split-five first gap, three non-change opportunities would also be negative (rows 1796/1797 and 1990/1991 under all three gaps, A2/b2 under two). A negative margin therefore follows from a short lag plus the split-five definition. It still shows that, under direct paths and correct assignment, these later voices began before click two arrived.

Opportunities share calls (rows 1911–1915 in sw085a003_20590, and b4/A4, A4/b5, b5/A5 in sw140b_Coda_27) and come from four dates, so the row-level p-value overstates independence. *Post hoc, after review in [#778](https://github.com/DenisSergeevitch/whales2human/pull/778):* reassigning joint changes over the 14 call-connected components instead of rows gives p = 2/48 = 0.042 (AUC 31/33 on components). With so few components, on rows that shaped W03, both p values are descriptive only. Both voices switching at a shared bout transition, where calls are also denser, would produce the same pattern. [Replay](../experiments/README.md#paired-starts).

Related open work: [#221](https://github.com/DenisSergeevitch/whales2human/pull/221) reports the 3/4 vs 0/15 split at fixed cutoffs; this check removes the cutoff instead. [#36](https://github.com/DenisSergeevitch/whales2human/pull/36) and [#57](https://github.com/DenisSergeevitch/whales2human/pull/57) bound how long the later voice could have waited using the same margins, whose sign follows from the short lag and the split-five first gap.

[Sharma et al. dialogues](../SOURCES.md#s01-dominica-dialogues) · [Gubnitsky et al. May recordings](../SOURCES.md#s04-may-recordings) · [19 opportunities](../experiments/paired-starts.csv) · [Replay](../experiments/README.md#paired-starts) · [A harder prediction](../theories/current/shared-rhythm.md) · [Robustness](paired-starts-robustness.md)

A [separate April array test](../theories/failed/vertical-order.md) found a strong waveform match inconsistent with direct arrival on all four channels. It yielded no usable pairs and leaves the examples here unchanged.

[Rebuild tagged paired starts](../experiments/source-replay.md) · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139). 13/13 tagged pairs matched. On 45 fixed trips sound scored 42 vs 43 for movement, or 40 vs 41 excluding two disputed calls. Reproduction only. Verify paths and assignment from synchronized audio.

## Public-label population check

Exploratory recount, not a held test ([#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258)). On the public [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table W03's rule admits 14 opportunities, including all 13 S01 rows of [paired-starts.csv](../experiments/paired-starts.csv), with 2/3 close and 0/11 farther joint switches. Dropping the regular-opening gate on the previous calls gives 907 pairs. Split by date, with 40 copies of the same exchange on a second tag removed, close pairs hold more joint switches on development dates (24/232 vs 17/463, one-sided Fisher p=0.0006) but not on the dates from 2015-04-01 that were already scored (5/80 vs 4/92, p=0.41). 31 of the 50 joint switches come from one tag on 2015-03-02; without it the development dates give 7/121 vs 3/212 (p=0.03). Joint switches have shorter lags (AUC 0.358). 84.3% of all close pairs start before the earlier call's second click could arrive, and a negative margin follows from a short lag, so the margin adds no evidence beyond the lag ([#778](https://github.com/DenisSergeevitch/whales2human/pull/778)). `Whale` labels have no voice check. [Notes](../experiments/w03-public-labels-funnels-part1.md) · [date split output](../experiments/w03-part5-date-split-output.txt).

A proposed regular-opening control in [#1322](https://github.com/DenisSergeevitch/whales2human/pull/1322) **does not discriminate between the explanations**. Its initial shape-specific claim is withdrawn: after cross-tag deduplication its 14 static regular pairs comprise 10 persistent and 4 one-change pairs, but **zero genuine two-voice regular transitions**. Static co-occurrence is 2/312 close versus 12/555 farther, with 2 close observed against 4.164 expected under the exact within-REC null (lower tail .089), and eight pairs come from one REC. This correction leaves W03 unchanged and still requires new independently assigned two-voice transitions. [Correction, counts and replay](../experiments/w03-public-labels-funnels-part4-regular-control.md).
