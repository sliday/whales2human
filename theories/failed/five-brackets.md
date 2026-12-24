# T-1809 · Does stronger compression within a rhythm help B keep five?

**The prediction missed.** Within the same rhythm class, the weighted
change rate was **7.28% after stronger compression and 6.60% after
weaker compression**. Accounting for earlier behavior left a difference
of **−2.54 percentage points** in the predicted direction (positive
would favor keeping five). Omitting the largest date gave **+1.72**.
Only eight distinct changes contributed. These recordings cannot settle
whether a smaller effect exists.

@ormeilu with OpenAI Codex · 2026-12-23 · [#1809](https://github.com/DenisSergeevitch/whales2human/pull/1809)
· [Plan](../../experiments/five-brackets/plan.md) · [Replay](../../experiments/README.md#t-1809)
· [Shared rhythm](../current/shared-rhythm.md) · exploratory

## Where duration and shape come apart

In [#1801](https://github.com/ormeilu/whales2human/blob/308fbee6c50f9429e198c7c841c50fa7cc68372d/theories/current/keep-five.md),
B made five clicks, then A made five. B changed count on its next
marked return after 15/158 compressed A calls and 1/53 others.
A compressed ending means the first two intervals take at least 60%
of the time spanned by the four. The compressed calls were longer
than every comparison in each of 11 mixed local groups.

We checked that separation **before requiring a return**.
Of 14 mixed groups on the same tag, REC and local A role, 13 already
separated. The sole crossing on 061b pairs A lines 514 and 908 in
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
(header 1). The compressed call was 9.369 ms shorter. Its B returned
with five. The other had no marked B return in the window. Their
starts were 1,829 s apart. A post hoc split by A's provisional
[Bout number](unanswered.md) puts them in bouts 28 and 41. **All 14**
mixed groups defined with Bout separate before follow-up, all nine
afterwards. All issued A marks have a Bout. A shared REC can span
many episodes.

We therefore tested a graded prediction **within** each class. Hold
A's local role and excerpt fixed. Sort opportunities by A duration.
Look for three neighbors where the middle call has a larger opening
share than both others, or a smaller share than both. Compare that
middle call with a weighted average of its neighbors at the same
mean duration. If the three durations were 600, 650 and 800 ms, the
two outer calls would get weights 3/4 and 1/4. This cancels a linear
trend in change risk with duration. It leaves curvature and other
differences between calls. It cannot estimate a jump between classes.

## What was available when

At A's marked end plus 250 ms, measure its opening share and use
the [#1801 history model](../../experiments/five-brackets/plan.md#compare)
to estimate B's chance of changing count on the next B mark within
10 s. The model uses both durations, classes, B's earlier pace and
shape, recent callers, overlap, timing and pre-A depth and depth change
from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
Compare changes after weaker minus stronger compression, first on
observed outcomes, then on observed minus predicted risk. The second
contrast is primary. A positive value favors the prediction. Neighbor
selection uses the whole excerpt for evaluation only. This tests a
direction, with no new live prediction model fitted to those neighbors.
[Opening mismatch](../current/count-surprise.md), [type persistence](wearer-heard-type.md)
and [uneven openings](irregular-count-repeat.md) tested other cues.

One primary tag per date, all previously studied. The 146 excerpts
have 3,038 marks and 17,060 listed clicks. Of 1,164 focal marks, 220
failed the prior five screen, 276 lacked A, 182 had an ineligible A,
207 had another B start by issue and 12 a competing other start.
Hiding later starts and pending endings preserved every issued decision
and input. The 267 issues comprised 198 compressed and 69 other.
Missing returns removed 36 and 13, disputed credits four and three.
The remaining 211 reproduce #1801. Missing marks cannot establish silence.

Before follow-up 180 issues entered 89 overlapping triples (74 compressed,
15 other). Missing returns broke 30 triples and disputes broke two.
No substitutes. The 57 complete triples (45 compressed, 12 other)
include 31 peaks and 26 troughs. Only 11 triples have mixed outcomes.
The replay prints every P/A/X line, probability and triple.

| Date · tag | Fold | Issued triples | Complete | Changes / distinct cases in complete triples | Raw difference, pp | Adjusted, pp |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-24 · 114b | b | 5 | 4 | 0/9 | 0 | −1.09 |
| 2014-04-29 · 119a | c | 1 | 0 | — | — | — |
| 2015-03-02 · 061b | d | 33 | 20 | 4/41 | −4.37 | −8.29 |
| 2015-03-19 · 078a | c | 5 | 1 | 1/3 | −100 | −96.01 |
| 2015-03-26 · 085a | c | 20 | 17 | 2/35 | +6.18 | +3.93 |
| 2015-03-31 · 090a | c | 13 | 7 | 1/13 | +9.51 | +7.61 |
| 2015-04-01 · 091b | c | 6 | 4 | 0/8 | 0 | +0.10 |
| 2015-04-07 · 097a | c | 2 | 2 | 0/4 | 0 | +0.85 |
| 2015-04-10 · 100b | b | 2 | 1 | 0/3 | 0 | +3.69 |
| 2016-05-12 · 133a | b | 2 | 1 | 0/3 | 0 | −0.26 |
| Three folds equally | | 89 | 57 | 8/119 | −0.68 | −2.54 |

106a, 103a and 115b contributed no triples. Models hold out entire
folds linked by date, shared focal IDs and adjacent days. Only c and d
had mixed outcomes, below five required. Even two unanimous independent
fair signs have one-sided probability 1/4. Shared animals, training rows
and overlapping triples preclude treating these as independent trials.

On 078a, A lines 1299, 1320, 1304 in duration order had B returns of
five, **six**, five at a compression peak. On 085a lines 1716, 1694,
1718 gave the same sequence at a trough, favoring the prediction.
The change following A line 371 appears in two adverse triples on 061b.

## How much room is there for duration alone?

Each issue has a net weight across its appearances. Within a group,
a risk curve increasing from zero to one can be built by mixing steps
at the ordered durations and constants. To find the most extreme
contrast take the largest absolute cumulative weight within each group
(allow either direction), then sum. A duration-only monotone model
allows **−39.37 to +39.37 pp** in expected raw difference. Allowing
arbitrary curves expands this to ±92.16 pp.

After seeing the score we also required each group's expected number
of changes to equal its observed total among distinct contributing
issues. Interpolating between pairs of steps in the same direction
suffices because only the mean count is fixed. The resulting range
**−4.66 to +5.76 pp** still includes the observed **−0.68 pp**.
These describe possible expectations under assumptions, not confidence
intervals. Separately, assigning any binary values to unscored issues
consistently across their appearances gives **−14.72 to +11.39 pp**
on all 89 triples. That calculation supposes every missing outcome
could be defined.

- Rotating residuals within excerpt, role and class gave a corrected
  upper tail of .637. This can also break remaining duration trends.
  Deleting b, c, d or e and refitting gave −5.15, −3.06, +1.72 and
  −2.53 pp. Removing d removes 061b, 20 of 57 triples.
- Summing gaps for duration gave −2.54 pp. Moving the pressure window
  back 100 ms gave −2.53 pp. Requiring no P/A overlap, at least
  500 ms between A end and X start and no A/X gap-vector match left
  five triples, 11 distinct cases, zero changes and −0.34 pp.
- Post hoc, 63 issued triples had one A Bout across all three calls.
  The 44 complete ones spanned 8–76 s between issues, with five changes
  in 92 distinct cases and −8.41 pp adjusted. The other 13 complete
  triples spanned 483–10,235 s. Bout labels are provisional.

## Checks and next test

Codex wrote the [plan](../../experiments/five-brackets/plan.md)
at `ef382f8a5`, scorer at `058744b30` and post hoc plan at `4d3fa9be4`.
A second calculation from issued P/A lines re-read the source,
rebuilt targets and triples, reused fitted probabilities and solved
the calibrated bounds by linear programming. It caught a rounding
difference. Binary floats put A line 362 at 1,000,539 µs. Decimal
ties-to-even gives 1,000,540. The calibrated upper limit changed
from .05759919 to .05759964. Both runs gave the same 89 triples,
57 complete and −.0253555 adjusted. The check now agrees within
0.0000001. Same analyst and recordings.

A local role may pool callers. Timing on one recorder cannot establish
direct arrival, absence of echoes, attachment or hearing. Pressure
alignment is assumed. The guard cannot exclude an action already
under way. The direction failed here. We have no evidence for adopting
the reverse rule.

On the existing [May 2018 sheets and clips](../current/count-repeat-transfer.md)
for 140b and 143a, first enumerate mixed-duration support within each
clip before linking returns. Check all five cue clicks in audio and
look for a compressed call between two ordinary calls in duration, or
vice versa. That tests the original binary distinction if there are
credible same-source comparisons. Pooled other voices and missing
aligned motion would still limit this to an annotation audit. A listener
test needs independently localized pairs with continuous coverage,
movement and enough changes on separate encounters.
