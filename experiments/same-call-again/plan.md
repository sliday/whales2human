# Plan: after a call that nobody answered, does a sperm whale give the same call again?

Owner @NikitaZhidkov. Written 24 December 2026 by Claude Code (Claude Opus 5.6), before any link between an answer and a repeat was computed by us. **Exploratory:** all these recordings were used here before.

A *coda* is a short pattern of clicks. The *wearer* is the whale that carries the tag, so we know which codas are hers. We call her *she* for short, the sex does not matter.

## Question

She gives a coda and nobody calls before her next one. Is the next one of the same type more often, or less often, than when another whale called in between?

Orangutans that were half understood repeated the same gesture, and those that were not understood at all changed to another ([Cartmill and Byrne 2007](https://doi.org/10.1016/j.cub.2007.06.069)). Chimpanzees did alike ([Roberts et al. 2013](https://doi.org/10.1007/s10071-012-0563-1)). Japanese macaques that get no reply call again and change the call ([Koda 2004](https://doi.org/10.1163/1568539042729685)). So a caller that minds the missing answer may do either. A caller that does not mind it does neither.

## What was done before

| Asked | Found |
| --- | --- |
| Does she stop calling, or call again, when nobody answers? [T-1317](../../theories/failed/unanswered.md) | Scored. No sign beyond what the recording read backwards shows |
| Does she call sooner? [T-1402](../../theories/current/pause-summary.md) | Her next coda comes later after another's. Closed on these tags |
| Is the next coda shorter ([T-1055](../../theories/failed/reply-shortening.md)), slower ([T-1071](../../theories/current/slower-retries.md)), more exact ([T-637](../../theories/failed/second-attempt.md))? | No, too few, no |
| **Is it of the same type?** [T-1074](../../theories/current/silent-repeat.md) | **Too few: 11 of 14 without an answer, 16 of 19 with one. Undecided by its own plan** |

This plan takes up the last row. T-1074 asked for matched calls within one recording piece on seven dates and was left with 33. We use every pair on 14 dates and correct for the differences by a model. Its dates are among ours, so this is a stronger reading of an open question and no independent repeat.

## Data and cases

[S19A](../../SOURCES.md#s19a-retagged-deployment), table of 3,933 codas, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `Date`, `TsTo`, `Duration`, `nClicks`, `ICI1` to `ICI40`, `Focal`, `guy_coda_type`.

- A coda runs from `TsTo` to `TsTo` plus the larger of `Duration` and the sum of its intervals. It is the wearer's if `Focal` is 1. Any other row on the tag is another whale's coda. A tag without wearer rows is left out (133b).
- A *session* is a run of codas of all voices without 60 s of silence.
- A *pair* is two wearer codas a and b in a row in one session, with 0 to 30 s from the end of a to the start of b.
- Left out: pairs with a coda credited to the wearers of two tags on one date (same number of clicks, every interval within 2 ms), pairs without a type, pairs with a row without caller flag between them.
- *Answered*: another whale's coda starts between a and b, later than 0.15 s after the start of a and earlier than 0.15 s before the start of b. Starts closer than that are joint starts and no answers ([T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)). *Unanswered*: none does.
- *Repeat*: `guy_coda_type` of b equals that of a.

Counts, taken without looking at repeats by answer: **1,183 pairs, 21 tags, 14 dates, 93 sessions, 568 unanswered, 615 answered.** Left out: 33 more than 30 s apart, 101 credited to two wearers, none for the other reasons. 80.4% of all pairs repeat the type.

**How much of the data meets the claim.** In 511 of the 615 answered pairs, a or b overlaps another whale's coda. Only 104 have an answer that stands alone in her silence. So "answered" mostly means "in a busy exchange", and the model has terms for overlap.

| Date | Pairs | Unanswered | Answered |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 75 | 45 | 30 |
| 2014-04-24 | 23 | 10 | 13 |
| 2014-04-29 | 34 | 25 | 9 |
| 2015-03-02 | 379 | 139 | 240 |
| 2015-03-19 | 89 | 45 | 44 |
| 2015-03-26 | 185 | 86 | 99 |
| 2015-03-31 | 149 | 94 | 55 |
| 2015-04-01 | 77 | 36 | 41 |
| 2015-04-07 | 13 | 5 | 8 |
| 2015-04-10 | 74 | 33 | 41 |
| 2016-04-12 | 39 | 21 | 18 |
| 2016-04-24 | 6 | 1 | 5 |
| 2016-05-12 | 25 | 21 | 4 |
| 2016-05-13 | 15 | 7 | 8 |

## Measure

A least-squares model of repeat (1 or 0). Its terms:

- **unanswered between a and b: the effect E, in points of repeat rate;**
- unanswered between the coda before a and a, and unanswered between b and the coda after b (each 0 if there is no such coda within 30 s, with a term for that);
- a overlaps another's coda, b overlaps another's coda;
- log of 1 plus the number of others' codas that start in the 60 s before a, the same for her own;
- log of the silence between a and b, and its square;
- log of 1 plus the seconds since the session began;
- a repeats the type before it;
- one term for each type of a that begins 25 pairs or more (`1+1+3`, `10i`, `4R2`, `5R1`, `5R2`, `5R3`, `6i`, `8R`);
- one term for each date.

**Rival: busy phases.** Exchanges have phases in which the others call a lot and she changes type a lot, without any reaction. Then the silence one step earlier or one step later tells as much about the repeat as the silence in the middle. A reaction to the missing answer can only come from the middle. So **Q = E minus the mean of the two neighbours**. The neighbour after b is also the test read backwards in time: it lies after the outcome.

**Chance.** In each session all the others' codas are moved together by a random time (5 to 95% of the session, around its end). That keeps her calls, their calls and the rhythm of both. 2,000 draws. p is the share of draws at least as far from their median as the real value, on both sides.

## Rule

| Verdict | Condition |
| --- | --- |
| **Same call again** | E and Q above 0, both p ≤ .05, E above 0 without 2 March 2015 |
| **Another form** | the same with E and Q below 0 |
| **Not told from shared phases** | p of E ≤ .05 but the rest not met |
| **No** (a difference of 10 points is unlikely) | p of E > .05, and the size of E plus 1.96 standard deviations of chance is below .10 |
| **Undecided** | anything else |

2 March 2015 holds 379 of the 1,183 pairs. We also print the effect without each date and an error over dates.

## Could it work?

Run before the score with the others' codas moved in time, so the real link was not seen. Her real repeats were kept and an effect was planted. 2,000 trials a row.

| Planted | Same again | Another form | Not told | No |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 2% | 2% | 2% | 95% |
| +5 points | 33% | 0% | 21% | 45% |
| +8 | 70% | 0% | 22% | 8% |
| **+10** | **89%** | 0% | 10% | 1% |
| −8 | 0% | 71% | 19% | 8% |
| −10 | 0% | 88% | 10% | 1% |

**So the test finds 8 points or more. It mostly misses 5, and it calls 5 points "no" in about half of the trials.** "No" therefore speaks only about 10 points. Is 10 plausible? She changes type in 20% of pairs. Ten points means, for example, 15% against 25%. The apes changed their choice by far more. We know of no figure for whales.

Planted artefacts, with no reaction at all (1,000 trials, last four rows 200):

| Artefact | Same again | Another form |
| --- | ---: | ---: |
| 10, 20, 30% of overlapped codas get a wrong type | 1, 1, 0% | 3, 4, 4% |
| 10, 20% of overlapped wearer codas missing from the table | 1, 1% | 2, 3% |
| Busy phases of about 10 s in which she changes more | **14%** | 0% |
| The same, 30 s | 2% | 0% |
| The same, 120 s | 3% | 1% |
| The same, 300 s | 2% | 1% |

**A shared phase as short as one or two calls looks like a reaction in one trial of seven.** No timing test on these tables can tell the two apart. "Same call again" would have to be worded so.

## What it cannot show

- *Unanswered* means that the table lists no other coda. Far or faint ones are missed.
- Another whale's coda in between need not be an answer to her.
- Nothing here shows that she heard it, or what either call means.
- What would settle a yes: tags on both whales, on dates never used here, with this program unchanged.

## After the score

Labelled as chosen after the score: a second program without shared code, the number of clicks in place of the type, silence in classes in place of its logarithm, only pairs without overlap, limits of 15 s and 60 s for the pair.

```sh
python3 -I experiments/same-call-again/score.py --test
python3 -I experiments/same-call-again/score.py TABLE --census
python3 -I experiments/same-call-again/score.py TABLE --power
python3 -I experiments/same-call-again/score.py TABLE --rivals
python3 -I experiments/same-call-again/score.py TABLE --score
```
