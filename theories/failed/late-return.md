# T02 · Does a whale delay its next call when another starts?

**We rejected the rule that doubles the odds of a delay.**
We made worse forecasts on all six development dates with cues.
Even if we count all 13 missing cued returns as late, the rule still loses.
We had too few later cues for a second decision.

On one later occasion we could follow the same three calls on two tags.
The wearer returned **49.6 ms** after its expected beat.
We cannot tell whether it heard the other whale or chose to keep time.

## Decide before the wearer returns

We used [Assayag and colleagues' S19A annotations](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs and colleagues' S06 sensors](../../SOURCES.md#s06-depth-and-posture).
We called the wearer B. A denotes a start that the annotators credited to a different whale.
We used one recorder per date for forecasts. We used the others to check assignments.

Suppose B starts two calls four seconds apart. We expect its next start four seconds after the second.
Half a second before that beat, we ask whether A started in the preceding 1.5 seconds.
If so, we double the odds that B will start at least half a second past the beat.
We compare with the same forecast from B's pace, prior calls, depth, pitch and earlier activity of both roles.
We score only the next marked B start within eight seconds of the decision.

In [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) the target was an early entry.
In [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) the authors counted starts after another call ended.
Here we test lateness relative to B's own previous interval.
The annotators supplied the roles. We could not verify them live at the first click.
At the decision, 60 of 79 development cues and all seven later cues were still in progress.
On 38 of 79 development cues, B started before the other call ended or at its end.
An onset and a completed call give different information.

## Delay forecasts

We held out one development date at a time. We used all seven development dates to fit the later forecasts.
We scored each date with mean squared probability error (Brier score). Lower is better.
We gave dates equal weight. Each count gives late returns over scored returns. A dash means no scored cue.

| Date and tag | With cue | No marked cue | Baseline | Raise odds |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | – | 5/9 | .38386 | .38386 |
| 2014-04-24 · 114b | 0/1 | 4/15 | .17951 | .18779 |
| 2014-04-29 · 119b | 0/1 | 1/12 | .13164 | .14190 |
| 2015-03-02 · 061b | 11/59 | 40/166 | .17976 | .19305 |
| 2015-03-19 · 078a | 2/7 | 10/26 | .22536 | .22560 |
| 2015-03-26 · 085a | 2/7 | 28/93 | .21658 | .21837 |
| 2015-03-31 · 090a | 0/4 | 17/60 | .19311 | .20081 |
| **Development** | **15/79** | **105/381** | **.21569** | **.22163** |
| 2015-04-01 · 091a | 2/3 | 6/23 | .21068 | .19835 |
| 2015-04-07 · 097a | – | 0/7 | .03850 | .03850 |
| 2015-04-10 · 100b | 1/2 | 9/30 | .21710 | .21262 |
| 2016-04-12 · 103a | – | 6/12 | .29136 | .29136 |
| 2016-04-24 · 115b | – | 2/3 | .42969 | .42969 |
| 2016-05-12 · 133a | – | 1/17 | .11008 | .11008 |
| 2016-05-13 · 134a | 0/2 | 2/7 | .18128 | .20202 |
| **Later** | **3/7** | **26/99** | **.21124** | **.21180** |

We required 30 cued forecasts across five dates, a saving of .005 and the [planned checks](../../experiments/late-return-plan.md).
The later sample provided seven cues on three dates. It includes the [spent dates](../../experiments/README.md#which-recordings-count).
We cannot use those observations as independent confirmation.

### Could we have increased the risk too much?

On development dates we lost .005937 against the baseline. Rotating cues within each recording cost .001910 on average.
Of 128 whole-date sign reversals, all matched or exceeded our saving in the predicted direction.
Omitting one test date at a time gave savings of −.006927 to −.004712.
Removing 061b before fitting still cost .004808. On later dates the omission range crossed zero (−.002709 to +.002802).

The training delay fraction beat both models (.20896 in development and .20934 later).
We checked a family of smaller and larger updates after the first result.
At each cue, move the forecast a fixed fraction `w` of the way to certainty.
For any `0 < w ≤ 1`, the development savings are negative.

| Starting forecast | Development saving | Later saving |
| --- | ---: | ---: |
| Motion and history | −.01293845 w − .05777021 w² | .00340315 w − .03391969 w² |
| Training fraction | −.01482825 w − .05690693 w² | .00080193 w − .03122627 w² |

Even the best later value for this family falls below .00009.
This result concerns a common fraction for all cues. A different rule might distinguish situations.

## Two views of the calls

Of 86 cued forecasts, 18 had another tag on the same date.
We estimated each clock offset without the target sequence.
We found a clock for 17 forecasts and unique matches for the three calls in four.
On two of those four, the second tag credited all three calls to other whales.
That leaves two triples with reciprocal roles. Both returned within half a second of the beat.

| Check | 29 April 2014 | 1 April 2015 |
| --- | ---: | ---: |
| B recorder, S19A rows for B, A, B | 119b · 3607–3609 | 091a · 2687–2689 |
| Companion rows for the same calls | 119a · 3512–3514 | 091b · 2757–2759 |
| Matched starts for clock | 76 | 34 |
| Previous B interval | 3.2698 s | 4.1607 s |
| A start after B | 1.5753 s | 3.5329 s |
| Next B start after B | 3.5306 s | 4.2103 s |
| B start after A ended | 801.0 ms | 353.1 ms |
| Relative arrival advantage for B, first and last | 1.2 and 0.7 ms | 4.6 and 4.8 ms |

Each recorder counted five clicks in each call. Every corresponding gap differed by less than .32 ms.
We subtracted A's intertag delay from B's, with the companion time minus the B recorder time.
Both signs fit a source nearer its own recorder. We lack independent locations, echo checks and clock drift measurements.
The earlier B start on 091a (2684) had two possible matches, 2754 and 2755. We kept it ambiguous.

### The pulse check missed both examples

We checked spacing **within** clicks as a separate source marker, following [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
On B's recorder, neither A call supplied three stable pulse measurements around the median.
If we raise odds only on cases that pass this check, we keep 33 development cues (nine late).
Across all 460 forecasts we lose .001837. The two later survivors both came from 091a and both returned late.
Two tags disagree on the click count for one possible match, rows 2683 and 2753 (four versus five).
Their pulse estimates also differ, 1.513 versus 3.133 ms.

We then checked each call on the tag that credited its own wearer.
We compared the pulse median with other recordings on that tag after removing disputed wearer credits.

- On 091a, both B calls (2.900 and 2.883 ms) fell within .10 ms of 2.917 ms across 39 reference calls.
  On 091b the A call (3.083 ms) agreed with 3.092 ms across 30 references.
  The three labels are plausible. The comparison uses the same deployments.
- On 119a the A call (3.333 ms) exceeded the reference of 3.125 ms across 17 calls by .208 ms.
  On 119b we found one usable reference. We cannot settle these roles.

## Coverage and limits

| Stage or exclusion | Development | Later |
| --- | ---: | ---: |
| Annotated calls / recordings | 2,461 / 101 | 609 / 52 |
| Wearer calls | 950 | 228 |
| First wearer call in a recording | 79 | 37 |
| Invalid or disputed history | 42 | 7 |
| Period outside 2–8 s | 109 | 13 |
| Prior call unfinished / ambiguous history | 4 / 3 | 0 / 5 |
| Return at or before decision | 131 | 26 |
| Inadequate sensor history | 12 | 0 |
| Eligible decisions | 570 | 140 |
| Missing return within horizon, cue / other | 13 / 96 | 1 / 31 |
| Disputed or tied target, cue / other | 0 / 1 | 1 / 1 |
| Scored returns / recordings | 460 / 57 | 106 / 26 |

We kept the fits fixed and added all missing or disputed outcomes to each date.
When we assigned all missing cued outcomes first to on-time and then to late, development savings ranged from −.006014 to −.002609.
Later savings ranged from −.001726 to +.003114. Uncued cases have equal loss under both forecasts.
The raw difference in delay rates could change sign. These bounds concern the forecast comparison.

Missing annotations could change the history itself. We cannot infer silence, a request to wait or an intention to reply.
We found the sensor files for both tags in S06. The [S07 clips](../../SOURCES.md#s07-wham-clips) lack a key to these tag times.
The next test needs continuous recordings and independent source locations before the forecast.
Check the sequence on 1 April against both raw audio channels before using it as a reference example.

[Plan and changes](../../experiments/late-return-plan.md) · [Replay and all decisions](../../experiments/README.md#late-returns) · [T02](../current/shared-rhythm.md)
