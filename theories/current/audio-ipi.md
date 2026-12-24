# Can the published pulse intervals of other whales' codas be trusted?

[T-748] · [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · @egbred · 2026-12-21 · audit of reused recordings and tables · bounds corrected 2026-12-22 after review

Detail page of the [tag audio audit](caller-audio.md), which also checks
the caller labels. This page holds the IPI estimator, the blind
adjudication and the sensitivity bounds.

**No, and the waveform is not a clean replacement either.** On codas
made by a whale other than the tag wearer, the published inter-pulse
interval (IPI) is wrong in an estimated **22.5 %** of views on
sw061b (2 March 2015), the one S19A tag that joins to public audio
([S19A](../../SOURCES.md#s19a-retagged-deployment); stratum Wilson bounds
17.0–29.5 %), and **36.7 %** in the 2018
worksheets ([S04](../../SOURCES.md#s04-may-recordings); 16.1–47.6 %).
"Wrong" means outside a blind reading of the waveform by more than
0.08 ms or 3 %. For the wearer's own codas the table is wrong in
**0 %** (S19A, bound 0–0.9 %) and **9.1 %** (S04, 3.8–14.7 %, mostly
small offsets). A careful waveform estimator does no better than
the table on these codas: its error is **16.9 %** (11.4–25.2 %) and
**29.9 %** (14.0–42.7 %), and both methods were wrong together on 9 of
the 29 largest S19A disagreements. By the rules written in advance
the table is *not trustworthy* for non-wearer codas and the waveform
estimator is *neither a replacement nor a validated screen*.

## What was measured

A sperm whale click is a train of pulses: the direct pulse and
reflections inside the head, spaced by the IPI (about 2.5–4 ms for
Dominica females). The IPI is used across this repository as a
proxy for which whale made a coda. Two tables publish it per click:
Assayag et al.'s retagged DSWP deployment (S19A, quantized to
1/120 ms) and the 2018 worksheets of [S04](../../SOURCES.md#s04-may-recordings)
(0.01 ms). For 2 March 2015 the stereo clips of
[S07](../../SOURCES.md#s07-wham-clips) are the same codas as
S19A lines 2–219 in recording, whale and time order (one clip,
1390, has no row; all 218 lengths match `Duration` within two
samples). S04 has 847 worksheet views with audio.

The [estimator](../../experiments/audio_ipi.py) was frozen before any
comparison with a table ([plan](../../experiments/audio-ipi-plan.md)):
band-pass 2–40 kHz, Hilbert envelope anchored on the largest peak
within 2 ms of the cue, envelope autocorrelation over 1–8 ms
averaged over the coda with a guard against IPI/2 and IPI/3
(a sub-multiple must be a local maximum at least half as strong and
carry comb energy at odd multiples), then per-click refinement with
sub-sample interpolation, and a cross-check against pulse spacing
and the cepstrum. It reports *confident*, *low* or *abstain*.
Clipped clicks are kept and flagged (35 % of S04 views contain one,
mostly the wearer's; S07 has almost none).

**Synthetic check.** 686 clean synthetic codas at SNR ≥ 15 dB with
confident output: median |error| **0.0034 ms**, one gross error
(0.15 %). With a strong surface echo or an extra pulse at 25–40 dB,
1–3 of 30 confident codas per condition read IPI/2. That is the
same failure seen in real data below.

**Label-free stability.** Confident on 70.2 % of the 218 S07 views
(87.0 % wearer, 53.6 % other) and 64.9 % of the 847 S04 views
(74.2 % wearer, 58.2 % other; 66.9 % of the 604 S04 views labelled
wearer or not). Among confident views the median spread of
per-click values is 0.003 ms. On confident wearer views that agree within 0.10 ms, the
estimator reads below the table by a median of 0.020 ms (S07) and
0.004 ms (S04). That is a method offset between envelope
autocorrelation with sub-sample interpolation and the tables' peak
picking, not an error of either.

## The blind adjudication

Disagreements between table and audio were drawn at random within
source × wearer × size strata (6 per disagreement stratum, 2 controls
with |d| ≤ 0.03 ms, seed 20261221), rendered as coded plots with no
values shown ([renderer](../../experiments/audio_ipi_cases.py)), and
read by eye as a point or range, or marked ambiguous. The readings'
SHA-256 was written into the plan before the key was opened. After the first sample was scored, a census was planned (plan
addendum) and read every remaining S19A non-wearer view with
|d| > 0.25 ms (23 more; readings hash recorded before the key was
opened). The first sample alone gave a non-wearer table error of
31.6 %; the census replaces it for that stratum. Either value gives the
same frozen decision (not trustworthy). Before submission a separate review agent had judged the
first prototype's 19 largest sw061b disagreements from its own plots.
On the nine clips where both made a table call, the verdicts agree 9/9.
The reader here knew that agent's overall split but not which coded
case was which clip.

| Group | Cases | Table wrong | Audio wrong | Both wrong | Both right | Ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Controls, \|d\| ≤ 0.03 ms | 8 | 0 | 0 | 0 | 8 | 0 |
| Wearer, \|d\| > 0.10 ms | 13 | 6 | 3 | 1 | 3 | 0 |
| Other whale, \|d\| > 0.10 ms, sample | 22 | 5 | 1 | 5 | 5 | 6 |
| Other whale, S19A \|d\| > 0.25 ms, census | 29 | 11 | 6 | 9 | 0 | 3 |

The table's errors on other whales' codas are of two kinds: about a
quarter are IPI/2 (an arrival halfway along the train taken as the
first reflection); most of the rest read 0.64–0.85 of the true
spacing, with single cases near IPI/3 and 1.8 × IPI. In the census,
19 of the 20 wrong table values are too low, at table values of
1.13–2.72 ms, and the halves sit at 1.19–1.69 ms. The one too-high
value is 4.33 ms. Halves are 5.6 % of all 99 sw061b non-wearer views
(5 of 26 decided census cases, weighted; Wilson 2.5–11.1 %). The waveform's
errors are similar in kind: IPI/2, or a strong early arrival at
1.0–1.6 ms or 2.0–2.4 ms taken as the first reflection. Neither side
is systematically right, which matches a review agent's earlier
count of implausible values (< 1.75 ms or > 4.5 ms) on both sides.

Error rates are stratum-weighted over all views with both values;
views where table and audio agree within 0.10 ms count as right for
both, since all eight controls were.

| Source, codas | Table error | Waveform error |
| --- | ---: | ---: |
| S19A wearer, sw061b | 0.0 % (0–0.9) | 1.2 % |
| S19A other whale, sw061b (census) | 22.5 % (17.0–29.5) | 16.9 % (11.4–25.2) |
| S04 wearer | 9.1 % (3.8–14.7) | 4.1 % |
| S04 other whale | 36.7 % (16.1–47.6) | 29.9 % (14.0–42.7) |

The waveform's replacement test needed (a) synthetic accuracy,
(b) at least 90 % of confident readings right where the two sides
disagree decisively, and (c) confident coverage of at least 70 % on
each source. (a) passed; (b) gave 7/8 in the first sample and 10/12
with the census; (c) gave 66.9 % of labelled S04 views (S07 70.6 % on the
original join, 70.2 % on the full one).

## What depends on non-wearer table IPIs

**Corrected after review (2026-12-22).** The first version of these
bounds made 22.5 % of all non-wearer values wrong at random and doubled
half of the errors. That is not the measured profile. In the census the
wrong values sit at low table values: 19 of 20 are too low, all at
2.72 ms or below, and a quarter are halves. The bounds below use a model
derived from the census
([audio_ipi_errors.py](../../experiments/audio_ipi_errors.py),
[plan addendum](../../experiments/audio-ipi-plan.md#addendum--part-3-error-model-corrected-after-the-maintainers-review-2026-12-22)).
The earlier uniform runs are kept only as an unrealistic worst case.

The model cuts the table value at the largest half error (1.69 ms) and
the largest too-low error (2.72 ms) of the census. At or below 1.69 ms a
value is wrong with probability 0.375 (6 of 16 sw061b values: five
halves and one third). From 1.69 to 2.72 ms the probability is 0.429
(15 of 35, stratum-weighted), and the table reads 0.64–0.95 of the truth.
Above 2.72 ms it is 0.024: one too-high value among 48, at 4.33 ms, where
the waveform reads 0.57 of the table. A wrong value takes one of the
measured ratios of its band. Simulated on the same 99 values, the model
gives a 22.3 % error rate, 94.8 % too low and 22.5 % halves, against
22.5 %, 95 % (19/20) and 25 % (5/20) measured. The pre-review model fails
the same self-test: 50 % halves and 48 % of its errors above 2.72 ms. A
ceiling run makes every value at or below 2.72 ms wrong.

**How far the model reaches on the 2015 pairs.** On sw090a/b and
sw091a/b only 21 of 583 non-wearer S19A values (3.6 %) lie at or below
2.72 ms. The model expects 21.5 wrong values there (3.7 %: 8.1 too low,
13.4 too high), and the ceiling 34.4 (5.9 %), against 131 at a flat
22.5 %. The two-tag links agree with this. The far view differs from
the wearer's own view by more than 25 % on 2 of 68 links (31 March) and
4 of 48 (1 April), where the model expects 2.0 and 2.5 wrong far views.
The model is tied to sw061b's values. An error of the same relative size
on a whale with a longer IPI could land above 2.72 ms, where only the
rare too-high error is modelled. No public audio exists to measure that.

Each check re-runs the published script unchanged on perturbed inputs
(seed and number of draws as before).

| Finding | Published | Measured model (ceiling) | Pre-review uniform, unrealistic worst case | Reading |
| --- | --- | --- | --- | --- |
| [Pair voice](pair-voice.md), 31 Mar 2015, 090a/b | two voices; 38/55, 13/13 | two voices in 150/200 draws, 50 mixed (ceiling 155/200). All 40 draws without a simulated too-high error keep two voices. | 165/200 | sensitive by the frozen rule, through the census's one too-high error; near view alone keeps two voices (41/55, 13/13) |
| Pair voice, 1 Apr 2015, 091a/b | two voices; 24/24, 19/24 | 200/200 (200/200) | 165/200 | not sensitive |
| [Alternating voices](alternating-voices.md) | A-B-A-B 17/75, alternatives 0 | A-B-A-B median 14/75 (11–17); an alternative pairing in 22 of 500 draws, never in more than one window (ceiling 14/75, 4 draws, up to two windows) | 10/75; alternatives in 5 of 500 draws | grouping holds |
| Alternating voices, "36 disagreed within a role" | 36/75 | windows expected to hold a wrong non-wearer value: 16.6 of 75, 11.1 of the 36 (ceiling 28.5 and 20.8) | 32.1 of 75 | table errors explain only part of the 36 |
| [Size and reply](../failed/size-reply.md) | larger 11/41 vs smaller 94/226, −0.148 | difference −0.063 (−0.170 to +0.021), above 0 in 18/200 draws; larger group 71 (59–83), of which 31 were smaller or abstained in the published labels, nearly all on 2 March 2015 (ceiling −0.016, above 0 in 64/200; larger group 113) | −0.115, above 0 in 3/200; larger group 100 | verdict holds in 182/200 draws, just inside the 10 % bar; on 2 March the size classes carry many table errors |
| [Two tags disagree on the pulses](../../discoveries/pulse-views.md) | 1.37 ms change on one tag only | S19A row 3648 reads 0.533–0.556 of the same coda on the other tag in every click (0.544 for the coda; inside the audit's half band, 0.44–0.56) | | most likely a half-type table error in one view |
| [Voice marker](voice-marker.md) | wearer rule from table IPIs | uses views where the two tags agree | | low exposure |

By the plan's rule a finding is *sensitive* if its verdict changes in at
least 10 % of draws or under either single-view recount. Under the
measured model the 31 March pair-voice verdict is sensitive and the
others are not. That one sensitivity comes entirely from applying the
census's single too-high error (2.4 %) to far views above 2.72 ms. On 60
of those 68 links the far view agrees with the wearer's own view within
0.10 ms, which such an error would not do. The pair-voice verdict for
31 March also sits close to its bar: 38 of 55 against 37 needed.

## Limits

One reader made all readings, by eye, from plots that show the
estimator's annotated peaks. Ambiguous readings (9 of 66) are left
out of their stratum, which favours whichever side is easier to
read. The S04 non-wearer rate rests on a sample of 6 per stratum,
hence its wide interval. Truth here is "what the waveform plainly
shows"; surface echoes that mimic a pulse train can fool both the
reader and the estimator. No S04 non-wearer stratum was censused.
The perturbation applies the measured error shapes in the table-to-truth
direction, tied to the table value as measured on one tag. It bounds
sensitivity and does not reconstruct the truth.

## Can doubling explain a disputed transition?

[Plan](../../experiments/pulse-octave-plan.md) · [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717) · 22 December 2026 · @SeiOkami.

**Inconclusive.** One transition outside the known 29 April 2014 example
met the frozen scoring rule, below the required six on two dates. On
that case, doubling every click interval in the lower-reading view
made the two tags disagree slightly more. The same-coda additive fit
reduced their disagreement. Both
estimates were tested on even clicks held out from choosing the coda,
the receiver and the offset. The values describe agreement between
measurements of the same annotated clicks.

| Date | Stable | One tag changed | Both changed | Missing paired IPI | Half candidate among one-tag changes | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 (known) | 44 | 5 | 2 | 0 | 2 | 2 |
| 19 March 2015 | 3 | 0 | 0 | 1 | 0 | 0 |
| 31 March 2015 | 74 | 12 | 6 | 0 | 1 | 1 |
| 1 April 2015 | 11 | 5 | 2 | 0 | 1 | 0 |
| 12 May 2016 | 6 | 0 | 0 | 0 | 0 | 0 |

The other three potential paired dates had no eligible transitions.
At 2 ms, 308 reciprocal links became 305 after the local clock check.
Among the 299 successive link pairs within tag pairs, 86 failed full
timeline adjacency, 16 crossed a REC boundary and 26 failed the gap or
nonoverlap screen. This left 171 transitions, including one missing
paired IPI coverage. The reversed-gap control gave zero links.
Outside 29 April, 2/17 one-tag changes and 0/94 stable transitions
showed the predeclared half/near-unity pattern on odd clicks. The 1 April
candidate (2674/2744 → 2675/2745) had its lower IPI on the tag that did
not change, so it was excluded from the primary score. The scorer
lists every one-tag change, including missed half candidates. At 2 ms,
two more 1 April transitions had an odd-click half candidate and changes
on both tags. The row pairs were 2688/2758 → 2689/2759 and
2689/2759 → 2690/2760. Both were outside the one-tag scoring rule.

| Timing match | S19A rows, earlier pair → later pair | Unchanged error | Doubled error | Additive error |
| --- | --- | ---: | ---: | ---: |
| 2 ms | 2147/2435 → 2148/2436 (31 March) | 1.181 ms | 1.214 ms | 0.661 ms |
| 1 ms sensitivity | 2687/2757 → 2688/2758 (1 April) | 0.842 ms | 1.483 ms | 0.858 ms |
| Both, known day | 3553/3647 → 3554/3648 and 3554/3648 → 3555/3649 | 1.450 ms | 0.242 ms | 0.050 ms |

On 31 March, three of seven readings on sw090a (S19A line 2147)
were in the 0.44–0.56 half band relative to sw090b (line 2435).
The ratios in click order were 0.568, 1.016, 0.995, 0.498, 0.477,
0.455 and 0.422. Clicks 4–6 fell in the band, clicks 1 and 7 fell
just outside it, and clicks 2 and 3 already agreed. The odd-click
median ratio of 0.523 met the planned half-candidate rule, with a
near-unity median ratio of 1.015 in the next coda.

The even-click readings on sw090a were 3.275, 1.658 and 1.517 ms,
against 3.225, 3.333 and 3.333 ms on sw090b. Doubling all three
changed their absolute errors to 3.325, 0.017 and 0.300 ms, with the
first error driving the mean of 1.214 ms. The same-coda additive
offset gave the lowest held-even error (0.661 ms) and left a
0.217 ms change in the even-click medians on sw090a, above the
0.20 ms threshold. Doubling brought that change below the threshold
to 0.117 ms. The mixed readings leave a per-click half-interval
explanation open.

On 29 April, doubling reduced the error to 0.242 ms and left the
even-click change in place. The additive fit removed the change and
gave 0.050 ms error. Both transitions share the same corrected coda.
An offset fitted on odd clicks of the same coda can also absorb a
genuine half reading if the IPI is approximately constant within that
coda. In an exploratory follow-up on the 31 March tag pair at 2 ms,
@abarsegov excluded both codas in the transition and estimated a median
offset of +0.008 ms from 171 other matched codas. This reduced the
held-even error from 1.181 to 1.178 ms, compared with 0.661 ms for the
same-coda fit. [Follow-up comment](https://github.com/DenisSergeevitch/whales2human/pull/1717#issuecomment-7980647079).

The stricter match increased the cohort to 190 transitions because
fewer rhythm matches competed for unique partners. It replaced the
sole primary case with a different date, where neither adjustment
removed the change. Omitting the sole scored date empties each
comparison, and the disjoint check leaves each primary count unchanged.
An independent recount rebuilt both cohorts and matched every scored
row and error.

**Method record, 22 December 2026.** Scored the frozen rules after the
draft opened. Printed the row locators for the planned 1 ms sensitivity
alongside those for 2 ms. Eligibility, corrections and verdict rules
were unchanged. The offset can fit a measurement discrepancy while
echo, orientation, pulse choice and a mistaken timing match remain
possible. No independent source reference is available for these
transitions. The next test needs waveform IPI on synchronized
recordings plus source tracks assigned without those pulse intervals.

### Replay

Use Python 3.11+ with no external packages, the pinned
[S19A table](../../SOURCES.md#s19a-retagged-deployment) outside the
checkout, and no manual scoring. The script verifies the SHA-256.

```sh
python3 -I experiments/pulse_octave.py "$S19A_CSV"
```

Expect 171 transitions at 2 ms and 190 at 1 ms. Each primary line
reports one case, one date and insufficient coverage. The error order
is unchanged, doubled, additive. Replay dates print year and day of
year. For each scored row, the three two-bit strings mark absolute
even-click changes of at least 0.20 ms on tags A and B under the three
methods in that order.

## Next test

Read the S19A non-wearer IPI from both tags' audio for the 2015
two-tag pairs (31 March and 1 April) and keep a view only where the two
receivers agree. That audio is not public. That is the measurement the pair and voice
findings need, and it does not depend on either table.
