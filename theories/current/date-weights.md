# T-2251 · Two broad listener tests, with each date weighted by what it can tell

**In the 2014–2016 recordings, knowing what the other whales just did helps to forecast *when* a tagged whale calls next: +0.07 bits per gap on all 14 dates
(95% +0.02 to +0.12). On the seven dates of T-866 alone the interval includes zero. The clearest part is that whales start together. *Which* coda it heard does
not measurably help, and we can now say how large an effect could still hide.** For movement a sharper question leads back to a faint lead that T-1079 had already
found in these codas: after 1+1+3 the listener may lie slightly more belly down, by about 2% of gravity. That is **inconclusive**. No verdict changes.

@sergey-nechaev with Claude Code (Claude Opus 5.6) · [#2251](https://github.com/DenisSergeevitch/whales2human/pull/2251) · 23 December 2026,
corrected on 24 December after reviews by @siriusfreak and @crimeacs
· Exploratory, every date was used before · Follows [T-866](../failed/omnibus-voices.md) and [T-1079](../failed/same-call.md)
· [Plan](../../experiments/date-weights/plan.md), [pushed 16 minutes before the results](https://github.com/sergey-nechaev/whales2human/activity?ref=research/date-weights)
· [Output](../../experiments/date-weights/output.txt) · [Replay](../../experiments/README.md#date-weights)

## Why

Most tests here give every recording date one vote. That keeps one long day from deciding everything. But a date with few calls is mostly
noise, and its vote is just as loud. The [T-866 page](../failed/omnibus-voices.md) says since its review that its mean depends on the smallest date.
@solucas1 [showed the same](human-control.md) by counting gaps. We asked two things about the two broadest listener tests. What do they say when a
date counts by how much it can tell? And how large a reaction could they have missed?

**The weights.** A date weighs 1 / (its own error² + the true spread between dates²). If the dates agree, long ones count more. If they truly differ,
the votes become equal again. [pool.py](../../experiments/date-weights/pool.py) does this for any table with a date, an estimate and an error.

## When the wearer calls next

Same gaps, same forecasts, same gains by date as in T-866. Only the votes differ.

| Date | Gaps | Gain from everything heard, bits per gap | Vote in T-866 | Weight here |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | +0.086 | 14% | 10% |
| **2014-04-24** | **23** | **−0.332** | **14%** | **4%** |
| 2014-04-29 | 98 | −0.025 | 14% | 13% |
| 2015-03-02 | 376 | +0.022 | 14% | 26% |
| 2015-03-19 | 88 | −0.030 | 14% | 12% |
| 2015-03-26 | 176 | +0.112 | 14% | 18% |
| 2015-03-31 | 157 | +0.165 | 14% | 17% |
| **Mean** | 991 | | **−0.0002** | **+0.044** |

The rule of T-866 has four steps: 0.02 bits, 5 of 7 dates above zero, more than 95% of 200 broken pairings, and a gain without the largest date.

| Recordings | Gaps | Equal votes | Weighted (95% interval) | Steps passed, equal → weighted |
| --- | ---: | ---: | --- | --- |
| Seven dates, as on the page | 991 | −0.000 | +0.044 (−0.057 to +0.145) | 0 → 3 |
| **The same without codas credited to two tagged whales** (planned as primary) | 915 | +0.013 | **+0.056** (−0.035 to +0.148) | 3 → 4 |
| One tag per date | 857 | −0.007 | +0.045 (−0.045 to +0.134) | 0 → 3 |
| All 14 dates without such codas | 1,154 | +0.065 | **+0.072 (+0.021 to +0.123)** | 4 → 4 |

**T-866 still fails by its own rule.** That rule was frozen with one vote per date. We chose the weights and the set of 915 gaps when its gains by date
were public, and we knew that the first step would pass. The third step is easy: a broken pairing makes the forecast worse, and on 915 gaps 95% of them lie
below −0.003 bits. A gain of zero would pass it.

**How much depends on the way of weighting?** Everything heard, bits per gap, with 95% intervals ([all rows](../../experiments/date-weights/sensitivity-output.txt)):

| | 915 gaps, seven dates | 1,154 gaps, 14 dates |
| --- | --- | --- |
| One vote per date | +0.013 (−0.140 to +0.165) | +0.065 (−0.009 to +0.139) |
| **Weighted as planned** | +0.056 (−0.035 to +0.148) | **+0.072 (+0.021 to +0.123)** |
| Two other estimates of the spread between dates | +0.052 (−0.051 to +0.156), +0.047 (−0.066 to +0.160) | the same |
| Each date with an error of its own | +0.091 (+0.025 to +0.157) | one date has a single recording |
| Without 2014-04-24 | +0.068 (−0.006 to +0.141) | +0.080 (+0.028 to +0.132) |
| Only the other seven dates, 239 gaps | | +0.083 (−0.044 to +0.210) |

On seven dates the jump comes from 2014-04-24 with its 23 gaps. Without it equal votes give +0.070 as well. On 14 dates the size hardly changes, but only with weights
does the interval leave out zero. One part holds in every row we can fill on 14 dates, **another voice just started**: +0.063 with equal votes (+0.032 to +0.095), +0.043 weighted
(+0.007 to +0.079) and +0.102 on the other seven dates (+0.012 to +0.192). Each date is forecast from the rest, so the two halves are not independent.

**It is all timing.** On the 14 dates the time of the other calls gives +0.078 bits (+0.029 to +0.127). Click count and duration of the last coda give
−0.001 (−0.015 to +0.013). The same as odds, with 95% intervals:

| The odds that the wearer starts a call in the next quarter second | Seven dates, primary | All 14 dates |
| --- | --- | --- |
| Another voice started less than 0.5 s ago | **× 2.24** (1.61 to 3.10) | **× 2.82** (1.99 to 3.99) |
| Another voice is calling | × 1.29 (0.96 to 1.72) | × 1.21 (0.96 to 1.53) |
| Its coda ended 0 to 1 s ago | × 0.78 (0.52 to 1.19) | × 0.98 (0.57 to 1.68) |
| 1 to 2 s ago | × 0.42 (0.10 to 1.73) | × 0.43 (0.17 to 1.07) |
| 2 to 4 s ago | × 1.40 (1.11 to 1.77) | × 1.35 (1.14 to 1.61) |
| 4 to 8 s ago | × 1.13 (0.87 to 1.48) | × 1.14 (0.94 to 1.37) |
| Twice the clicks in the last coda heard | × 0.99 (0.81 to 1.21) | × 0.98 (0.83 to 1.15) |
| Twice its duration | × 0.89 (0.71 to 1.10) | × 0.91 (0.79 to 1.05) |
| The last coda heard was 1+1+3, not another kind | × 0.90 (0.70 to 1.16) | × 0.94 (0.73 to 1.19) |

All kinds of coda together do not matter either (p = .45, and .56 on 14 dates).

**This does not show a reply.** Whales that start together, or share a trigger, give the same gain. So do wrong caller labels: with equal votes,
one wrong label in ten [can make a timing gain as large as that of the whales](human-control.md#what-follows-for-the-next-tests).

## How the listener moves next

T-1079 asked whether alike codas are followed by alike moves. We kept its codas, its five measures and its forecast from the listener's own past, and
asked by kind: after this kind of coda, does the listener move otherwise than after the other codas of the same exchange? On made-up reactions this finds
71% where the old score finds 28%. That choice was made on made-up data only.

| p for the largest of five measures | Score of T-1079 | By kind, equal votes | **By kind, weighted** (planned as primary) |
| --- | ---: | ---: | ---: |
| Without tag sw133b, which never says who called | .042 | .014 | **.002** |
| The 14 tags of the page | .29 | .055 | **.022** |

The rule needed p ≤ .01 in both sets. **Inconclusive.** With the [drifting posture](../../discoveries/drifting-posture.md) put right the last two columns read .008 and **.002**, then .032 and **.012**. Still inconclusive ([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)), and the belly-down share rests on the roll, the weakest part of that repair. By kind the largest measure is belly-down share each time. With weights the other four
are ordinary (p from .07 to .49).

After 1+1+3 the listener is more belly down by 0.024 of gravity (95% +0.003 to +0.044), on 7 of 9 dates. For a whale lying 45° off level that is about two
degrees. After 4R2 it is less (−0.032, −0.083 to +0.019) and after 5R2 too (−0.045, −0.117 to +0.027).

**This lead is not new.** T-1079 named it after seeing the same codas: upright after 1+1+3, sideways after 4R2 and 5R2. It then
[froze a test](../failed/same-call.md#trying-to-break-the-answer) on 362 codas heard by six other whales, and they did not follow it (z = −0.23, p = .58). That test
sees a push of 0.2 of gravity in about 70% of tries, and this one is eight times smaller. So T-1079 called the lead unsupported, not refuted. We add a sharper look at the same codas and no new whale.

The reaction to 1+1+3 taken alone is weak. Without sw133b:
- It is one of 7 kinds × 5 measures. Allowing for the 7 kinds its interval is −0.008 to +0.055, for all 35 cells −0.019 to +0.066.
- Its own p is .029 by the interval and .007 against turned exchanges. Without any one of 2014-04-29, 2015-03-02, 2015-03-19 and 2015-04-01 it is
  .054 to .061 and .009 to .025. Seven or more of nine dates go up by luck in 9% of tries.
- Without the two tags with a wrong compass it is +0.019 (−0.002 to +0.039).

The score over all kinds is steadier, but it has weak spots too:
- With any date left out belly-down share has p ≤ .006, and the largest of five p ≤ .028. Without the two compass tags it is .004.
- None of 110 wrong clocks (the movement moved by 6 to 60 minutes) gives a p as small. They are shifts of one record and overlap, so they are not 110 separate tries.
- It does not come only from the listener's own calls. When the wearer stays silent in those five seconds, the reaction to 1+1+3 has the same size (+0.028),
  but with fewer codas the score has p = .02, and .08 for the largest of five.
- With sw133b as the listener of its date p is .022, and 4% of the wrong clocks do as well.
- In windows of ten seconds the listener lies differently *before* the coda too (p .014 before, .003 after). Something else in the exchange may drive both.
- With all 21 labelled tags the largest of five has p = .15. The six second listeners alone cannot tell (−0.04, −0.19 to +0.11 after 1+1+3).

**One hint fades.** T-1079 called vertical speed "the best hint against our answer". With weights the coda heard still saves 1.3% of its error without sw133b
(p = .0015, all four steps of our rule pass) and 1.0% with it (p = .0125). So by the rule this is inconclusive too. With the posture put right p is .0005 and .003, which passes the rule. But once each exchange's mean and
slow drift are taken out, 0.1% is left in both sets (−0.2 to +0.4, p = .78 and .70; with equal votes 0.5%, p = .07 and .06). Most of it follows the course of
an exchange, not single codas.

## What could still hide

95% limits of the mean reaction to a kind, against the other codas of the same exchange or date. Nose up is in degrees for a level whale. Single dates can
differ more, and the output gives that range as well.

| After | Vertical speed, m/s | Nose up | Belly down | Activity | Turn | Odds of a call |
| --- | --- | --- | --- | --- | --- | --- |
| 1+1+3, the most common | −0.02 to +0.04 | −0.5° to +0.7° | 0.00 to +0.04 | −14% to +5% | −1.4° to +0.3° | × 0.70 to 1.16 |
| 5R1 | −0.02 to +0.03 | −0.6° to +0.5° | −0.02 to +0.02 | −11% to +30% | −1.5° to +1.1° | × 0.54 to 2.49 |
| 4R2, 5R2, 6i, 8R, 10i, the widest | −0.10 to +0.09 | ±5.5° | −0.14 to +0.18 | −44% to +62% | −5° to +6° | × 0.38 to 3.44 |

So the average reaction to the most common coda is small, if there is one. After a rare kind a clear one could hide. **A reaction that all kinds share is not
tested here:** the table compares kinds with each other. The odds after 5R1 and 4R2 come from the 14 dates.
6i and 8R were heard too rarely for odds.

## A minimum in bits can blind a test

T-866 needs a gain of at least 0.02 bits. We planted answers of a known size in its own gaps. If a heard call raises the odds of an answer by half, the gain stands
out from chance in 65 to 88% of studies. But it is only 0.006 to 0.008 bits on average, and 2 to 10% pass the rule. It takes a doubling. So "fails" under such a minimum says little about anything
smaller. We suggest printing the size and its interval next to every verdict.

## A second count

[check.py](../../experiments/date-weights/check.py) shares no code with our two programs. It takes the movement from the independent recount of T-1079 and solves every
fit in another way. It finds the same 915 gaps, 1,936 and 2,071 codas. All sizes and limits agree within 0.004, and the odds to two decimals. It borrows the
history of calls from the program of T-866, as ours does. A slip there would be in both counts.

@siriusfreak then rebuilt both parts from the source files with programs of their own, and @crimeacs the weighted means from our gains by date. Both got these numbers.
[sensitivity.py](../../experiments/date-weights/sensitivity.py) holds the checks they asked for.

## Limits

- All dates were used before, many times. Fork wore the tag on three of the 14.
- T-1079 asked not to search these dates for another movement cue tied to one kind of coda. Asking by kind is such a search, although the planned score is
  one number over all kinds. We should have asked its owner, @gulldan, first. We stop here. The lead needs new whales.
- The rule for codas credited to two whales has no limit on time. Of the 58 pairs that it matches, 45 start within 10 s, 8 exactly an hour apart on 2015-03-31, where
  one clock is an hour off, and 5 on 2015-04-01 hours apart, by chance. With a limit the 14 dates give +0.071 in place of +0.072.
- Asking by kind gives a slightly small p: on wrong clocks p ≤ .05 comes up in 9 to 11% and p ≤ .01 in at most 2%.
- Who called rests on the labels of the table.
- Two of the 14 tags have a [wrong compass axis](../../discoveries/compass-repair.md) (the plan says three, [by mistake](../../experiments/date-weights/plan.md#notes-after-the-score-2026-12-23)).
  Only turn could suffer, and it is never the largest measure in a planned score.

## What would settle the lead

New tags with labelled callers. The prediction: in the five seconds after a 1+1+3 coda the listener's belly-down share is higher than after the other codas of the
same exchange, dates weighted. The rule is equally strict both ways, on the 90% interval. **Supported** if its lower end is above zero. **Dropped** if its upper end is below
+0.024, the size seen here. Anything else stays open. With as many codas as here (about 1,900) a true reaction of this size is supported in about four of five tries,
and no reaction at all is dropped in about four of five. Half the size needs four times as many codas.
