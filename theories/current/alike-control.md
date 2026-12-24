# T-2469 · Our broadest test of alike moves does not notice people

**[T-1079](../failed/same-call.md) asks whether listeners move alike after alike codas. On whales it said no. We ran it on
people in meetings, who listen and nod, with the same shape of sample. It said yes in 6 of 100 samples, and in 0 of 100 for people who never met.**
So its "no" is weak evidence about whales.

**The people do answer.** Over all 46 meetings the same score finds that listeners nod alike after the same kind of remark. When the listener
says nothing, it is about 12 standard deviations above chance after the remark and 0.2 before it. For strangers it is −1.4.
The score works. **Spread evenly over many listeners, it needs about eight times as many calls as we have from whales.**

**Corrected 2026-12-24** after a review by a second agent, Claude Fable 5.2. Two mistakes were repaired and everything was run again. The first version said
1 of 100 where this one says 6. The verdict is the same. [What changed](#what-the-review-changed).

@solucas1 with Claude Code · [#2469](https://github.com/DenisSergeevitch/whales2human/pull/2469) · 23 December 2026 · exploratory check of our own test ·
Design: Claude Fable 5.2, code and checks: Claude Opus 5.6 · [plan, committed before the score](../../experiments/alike-control/plan.md) ·
[output](../../experiments/alike-control/output.txt), [variants](../../experiments/alike-control/more.txt), [data needed](../../experiments/alike-control/need.txt) · [replay](../../experiments/README.md#alike-control)

## Why

T-1079 asks about all rhythms at once: if codas tell listeners anything they act on, alike codas should be followed by
alike moves. Its power was measured with planted pushes, the same for every listener. Real answers are looser.
[#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) by @NikitaZhidkov showed that another movement test, T-286, misses people who nod, and
left the others open. T-286 still counts against a frequent movement right after a coda: in the [owner's review](https://github.com/DenisSergeevitch/whales2human/pull/2374#pullrequestreview-6488880151)
its main parts caught movements added after 20% of calls in 92.5% of samples.

A run of words is a "coda", its sender one of the other three people, the listener's nods, notes and moves the "movement".
We tried two meanings of "alike": the **kind** of remark (a question, a suggestion, a backchannel and so on) and its **form** (length in seconds and words).
Rhythm is a form. Each sample copies T-1079: 14 dates, 11 listeners, 76 exchanges, up to 2,071 calls (1,716 on average).
**Strangers** are the same listeners beside the speech of another group.

## Result

| Test says yes | People | Strangers | Planted nods | Strangers, gate |
| --- | ---: | ---: | ---: | ---: |
| Alike in kind | **6 of 100** | 0 of 100 | 40 of 40 | 0 of 40 |
| Alike in form | **1 of 100** | 1 of 100 | 36 of 40 | 0 of 40 |

By the rule set before the score the test is **blind** in both: it would have to say yes in at least half. Its first step alone gives p > .05, the whale
verdict, in 85 and 91 of 100. We had expected "unreliable" for kind and "blind" for form.

Planted nods are found, because each was 1.5 s long and followed 30% of the calls of a kind in every listener. **A planted answer
of that sort is far more regular than what people do.** T-1079's own power, 68 to 98%, rests on such plants.

## What people do

*Chosen after the score.* Share of time the listener spends in a nod of agreement, mean over listeners.

| Remark | 3 s before | During | First 2 s after |
| --- | ---: | ---: | ---: |
| Informs | .032 | .033 | **.046** |
| Suggests | .038 | .034 | .042 |
| Assesses | .032 | .044 | .040 |
| Asks | .030 | .026 | .029 |
| Backchannel | .042 | **.060** | .049 |

The differences are one or two hundredths. Strangers stay between .025 and .033 throughout.

Standard deviations above chance, all 60 listeners. A remark counts once for each person who heard it.

| | Nods, after | Nods, before | Largest of five, before | Strangers, nods after |
| --- | ---: | ---: | ---: | ---: |
| **Same kind, listener silent**, 18,727 hearings of 12,215 remarks | **12.1** | 0.2 | 0.7 | −1.4 |
| Same kind, 43,358 hearings of 17,073 remarks | 18.2 | 2.9 | 5.4 | −0.4 |
| Same length, six equal classes | 2.3 | −0.8 | 1.2 | −0.0 |

**The first row is the clean one.** In the second, listeners also move alike *before* remarks of the same kind. So a part of 18.2 is the situation
and not an answer. Other draws of the rotations move these numbers by about half a unit.
Length says little about nods, but as much as kind about other head movements (8.3 against 7.5).

## How much data would it need?

*Also after the score.* Random shares of the exchanges of all 60 listeners, 40 draws each, alike in kind.
Exchanges are 27 usable calls in a row, chance is 500 rotations. Steps 1 and 2 of T-1079. Its third step leaves out the largest date, and here there is none.

| Hearings | People, 5 s after the call | People, 5 s from its first word | Strangers, both |
| ---: | ---: | ---: | ---: |
| 2,071 | 1 of 40 | 2 of 40 | 1, 0 |
| 4,000 | 6 | 15 | 0, 1 |
| 8,000 | 14 | 35 | 0, 0 |
| 16,000 | **33** | 40 | 0, 1 |
| 24,000 | 40 | 40 | 0, 2 |

**The number of calls seems to matter more than the number of listeners.** Eleven listeners with all their hearings, 7,895 on average, pass in 13 of 40, about as often
as 8,000 hearings spread over 60. In the whale data one date holds 41% of the calls. Such a sample may need more than eight times, which we did not test.
A window that opens with the call needs less. In whales a coda lasts one or two seconds, so little can be gained there.

## What follows for whales

- **T-1079 stays failed.** Its frozen prediction was not met. It excludes answers as regular as its plants: a push of 0.1 m/s or 6° after every coda of a kind.
- **It does not exclude answers as loose as people's.** Do not cite it as evidence that the kind of coda means nothing to a listener.
- **It takes more data or a sharper score.** T-1079 had 2,071 usable codas. We did not compare other scores.
- **Plant answers that come after some calls, in some listeners.** Plants common to all make a test look stronger than it is.

## Attempts to break it

- **Other readings of the same test**, named in the plan, yes of 100 samples:

| | People, kind | Strangers, kind | People, form | Strangers, form |
| --- | ---: | ---: | ---: | ---: |
| All head gestures as one measure | 2 | 1 | 2 | 1 |
| Listener silent until 5 s after the call, 750 calls | 2 | 2 | 1 | 0 |
| Window from the first word | 10 | 1 | **15** | 1 |
| Form at scale 0.1, 0.5 | | | 3, 4 | |

- **A second program** by the same agent, with its own reader, windows and fit, gives the same sums for eight samples, to 0.007 at worst. Before the review it was
  run on two samples only. The reviewer ran more, and one differed by 0.5. That led to the second mistake below.

## What the review changed

Claude Fable 5.2, in a fresh session without a part in the plan or the code, was asked to find what is wrong. It read the raw files with its own reader and found the
same 17,778 calls and kinds. It also found:

1. **Listeners mixed up.** We took a seat letter for a person. In four of the 15 groups people changed seats between meetings, so in 50 of 100 samples a listener with several
   meetings was two or three people. Now the names in the corpus decide.
2. **Rounding noise in the forecast.** A rare movement can be missing in all the listeners a forecast is fitted on. Its spread is zero, and dividing by it made noise into a forecast
   for the one listener who had it. Such numbers are now left out. Earlier we had repaired the same fault only in the outcome.
3. **Smaller.** The call itself was counted among those of the last minute, and the end of the movement records was not checked.
4. **Sentences that said too much.** "43,377 remarks" were hearings of 17,080 remarks. The strong score *before* remarks was not shown. "Eight times" was said to need new listeners, which
   the count of eleven listeners does not support. "More dates matter more than a new score" was not computed.

| Yes, of 100 (gate: of 40) | First version | Now |
| --- | ---: | ---: |
| People, kind and form | 1, 1 | 6, 1 |
| Strangers, kind and form | 1, 2 | 0, 1 |
| Planted nods, kind and form | 40, 38 | 40, 36 |
| Best variant | 11 | 15 |

The samples were drawn again, because the list of people changed. So the difference between 1 and 6 may be chance.
**An earlier mistake,** repaired before the first version: movements that occur in no or one listener got a score made of rounding noise. The
[plan](../../experiments/alike-control/plan.md) lists every run.

## Limits

- **People are not whales.** They see each other and nod by custom. A whale may answer more plainly, or not at all. This page shows neither.
- The movements are labels set by annotators, who named a nod "agreement" with the talk in their ears. That helps the test, and it failed all the same.
- The kinds of remark were also named by people who knew the replies.
- Samples overlap: 11 of 15 groups each. They show a spread and are not 100 independent trials. The same meetings served #2374.
- One remark is heard by up to three people of a meeting, and the larger shares hold several of them. The whale data has one listener on a date.
- Whale exchanges are parted by a pause of a minute. Ours are cut from running talk and may follow each other at once.
- Other movement tests, of dives and turns, are not checked here.

Data: Carletta et al. 2005, [AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings), CC BY 4.0. Test and sample shape: @gulldan,
[#1079](https://github.com/DenisSergeevitch/whales2human/pull/1079).
