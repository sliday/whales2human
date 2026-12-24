# T-2332 · Does a whale take up a change of tempo it has just heard?

**Not shown, and not ruled out.** When one whale's coda is a little faster or slower than expected, the next coda of another whale leans the same way by about a tenth. It leans about as much when the second whale began **before the first whale's second click**. That whale had no tempo to hear **when it started**. But both whales went on calling, so **either could still have adjusted to the other during the codas**. This test cannot exclude that.

The planned rule was met, narrowly. It becomes inconclusive without any one of four dates, and under most other ways to draw the coda kinds. Whether whales follow each other's tempo stays **undetermined**.

As a forecast the other whale's coda is worth little here. It lowers the error by 0.8% beyond what both whales did before.

*Corrected 24 December 2026 after review by @DenisSergeevitch, @siriusfreak and @solucas1. The first version said that this agreement "does not need listening" and that the two whales "could not have informed each other". The timing does not support that. The planned numbers are unchanged. The [review checks](#what-the-reviewers-found) are new.*

2026-12-23 · exploratory, on reused dates · @tot1342 · [#2332](https://github.com/DenisSergeevitch/whales2human/pull/2332) · Claude Code chose the question, wrote both programs and tried to break the result · [Plan](../../experiments/tempo-news/plan.md) and [its commit](https://github.com/tot1342/whales2human/commit/770df2a37) (see [order](#order-of-plan-and-score)) · [Output](../../experiments/tempo-news/output.txt) · [Replay](../../experiments/README.md#tempo-news)

## Why this question

[T-1866](../current/tempo-agreement-scale.md) found that two whales are closer in tempo within 5 s than across an episode. It could not say whether one answers the other or both follow the same mood. [T-34](rubato-following.md) and [T-177](rubato-overlap.md) looked at the same encounters without separating what could have been heard.

Two whales often start almost together. If B starts before A's second click, A has not yet produced a single gap. B cannot know A's tempo **at that moment**. A's gaps arrive while B is calling. [W03](../../discoveries/paired-starts.md) used this on two dates. Here it is the control on all fourteen.

## Result

*News* is A's tempo beyond what the previous codas of both whales foretell. The share is how much of it shows in B. Intervals resample dates.

| B started | Pairs | Share of A's news in B (95%) |
| --- | ---: | ---: |
| 0.5 to 5 s after A had finished, **heard in full** | 948 | **+0.104** (+0.017 to +0.211) |
| in between, **partly heard** | 486 | +0.070 (+0.020 to +0.205) |
| before A's second click, **no tempo to hear at the start** ("deaf" below) | 329 | **+0.129** (+0.016 to +0.326) |
| **Heard minus deaf** | | **−0.025** (−0.243 to +0.092) |

Following after a coda predicts a difference above zero. One state shared by both whales predicts none, or less. So does adjusting **during** the codas, which would raise the deaf arm. By the frozen rule the verdict is **hearing not needed**. Its limit: "deaf" holds only for the moment B starts, while the score uses both whole codas.

**Could the test see following?** Planted on the real timetable before the score, a whale taking up half of the news was found in 200 of 200 worlds, .3 of it in 149, .2 in 25. The plan asked for 80% at .3 and got 74.5%. With .2 planted, the rule still said "hearing not needed" in 84 of 200 worlds. So the verdict cannot tell weak following from none.

## Trying to break it

The first five were listed in the plan. The rest came after the score. None has a vote. The [output](../../experiments/tempo-news/output.txt) has every check, also pairs of one kind (difference +0.015, −0.458 to +0.227).

| Attack | Found | Reading |
| --- | --- | --- |
| Tempo of the first gap only | heard +0.165, deaf +0.201 (+0.085 to +0.347) | Same picture, but B's first gap was often still open when A's was complete ([below](#what-the-reviewers-found)) |
| Deaf pairs at least 20 ms apart | deaf +0.170 (−0.012 to +0.367) | Interval now includes zero |
| **Dates weighted equally** | deaf **−0.123** (−0.570 to +0.321), difference +0.254 (−0.192 to +0.678). On the nine dates with five or more deaf pairs: deaf **+0.233** (+0.072 to +0.371), difference −0.132 (−0.290 to +0.060) | **No support on all dates**, where five dates with one to four deaf pairs count fully. Support on the nine |
| **Heard pairs within 2 s of A's end** | heard **+0.216**, difference +0.087 (−0.070 to +0.388). After 2 s: +0.059 | Agreement fades in seconds. **Quick following could hide here** |
| S01, the same recordings in another table | heard +0.079, deaf +0.155 (+0.092 to +0.296), difference −0.075 (−0.258 to +0.021) | Same verdict, not a replication |
| **Leave out one date** | Without 061, 078, 085 or 103 the deaf interval includes zero | **Verdict lost on 4 of 14 dates** |
| News shuffled within dates | heard p = .005, deaf p = .009 | Agreement is there in both arms |
| Without the five strongest deaf pairs | deaf +0.168 (+0.053 to +0.336) | Not made by a few pairs |
| Forecast of B on dates left out | error −0.8% with A's coda heard (9 of 14 dates), −0.4% deaf (9 of 14) | Hardly useful as a forecast |

A [second program](../../experiments/tempo-news/check.py) with no shared code gives the same 948, 486 and 329 pairs and the same shares. The same agent wrote both. That checks the arithmetic and not the design.

## What the reviewers found

Added 24 December 2026, chosen after the score. [Program](../../experiments/tempo-news/review.py), last part of the [output](../../experiments/tempo-news/output.txt).

**The control is deaf only at the start.** In all 329 deaf pairs B is still calling after A's second click, for a median of 0.82 s, and 955 of B's 1,324 gaps begin after it. In 326 pairs B's second click comes before A's last, so A could adjust to B as well.

**The first gap does not repair this.** In 299 pairs B's second click comes after A's second, by a median of 0.14 s over all 329. B had a short time to react.

| First gap, deaf pairs | Pairs | Share (95%) | B's second click after A's, median |
| --- | ---: | ---: | ---: |
| All | 329 | +0.201 (+0.085 to +0.347) | 0.14 s |
| B's second click less than 0.1 s after A's, or before it | 126 | +0.174 (−0.270 to +0.315) | 0.05 s |
| Starts less than 0.1 s apart | 118 | +0.155 (−0.085 to +0.369) | 0.06 s |
| Starts 0.1 s or more apart | 211 | +0.108 (−0.032 to +0.415) | 0.21 s |

With least time to react the estimate stays positive, but its interval includes zero. With one common share and a separate level and history for the two start groups it is +0.138, so part of +0.201 is a difference between the groups.

**The result depends on how a kind is drawn.** The planned kind "five clicks, no long gap" mixes 1,846 codas labelled 1+1+3 (mean ln gap −1.31) with 701 labelled 5R (−2.25). Their tempo news partly says which type was called.

| Centring | Heard | Deaf | Heard minus deaf | Rule |
| --- | ---: | ---: | ---: | --- |
| As planned | +0.104 | +0.129 (+0.016 to +0.326) | −0.025 (−0.243 to +0.092) | Hearing not needed |
| By shape, first two gaps over 1.3 times the last two | +0.120 | +0.098 (+0.007 to +0.226) | +0.022 (−0.200 to +0.188) | **Inconclusive** |
| The same, 1.5 times | +0.257 | +0.093 (−0.006 to +0.270) | +0.164 (−0.087 to +0.355) | **Inconclusive** |
| By label: 1+1+3, all 5R, other | +0.301 | +0.102 (−0.010 to +0.289) | +0.199 (−0.149 to +0.395) | **Inconclusive** |
| By label, with 5R1, 5R2 and 5R3 apart | +0.126 | +0.144 (+0.004 to +0.358) | −0.018 (−0.242 to +0.122) | Hearing not needed |
| No kinds, each label its own centre | +0.087 | +0.051 (−0.123 to +0.264) | +0.036 (−0.124 to +0.193) | **Inconclusive** |

In no version does the interval of the difference exclude zero, on either side. The size of the agreement is not settled either: a tenth as planned, but from .09 to .30 in the heard arm.

**Near copies.** Without the 12 deaf pairs with every gap within 15 ms, deaf is +0.114 (−0.010 to +0.319). Without the 19 within 20 ms it is +0.107 (−0.020 to +0.318). Both are **inconclusive**. Eight deaf pairs start at exactly the same time under two labels. They are four couples of codas, each counted in both directions. Their gaps differ by 28 ms or more, or their click counts differ, so they are not plain copies. Without them the verdict stays (deaf +0.134). We had no audio to check these marks.

**Dates.** 2 March 2015 (061) has 133 of the deaf pairs but a share of only +0.02 on its own. The largest single dates are 085 (+0.41 on 52), 106, 133 and 103. With a separate level for each date the deaf share is +0.139.

### Order of plan and score

The plan was first committed at 18:55:25 UTC on 23 December, and the first real score ran directly after. The result was committed at 18:57:24. Rewriting the author field later gave both commits the same time, so git cannot show this order. The reader has only our word.

## What this does and does not show

- **Shown on these dates, with the planned kinds:** agreement on tempo news also occurs where the second whale had no tempo to hear when it started. A study that finds such agreement after a call should compare it with such pairs before calling it a reply.
- **Not excluded: adjustment by either whale during the codas.** It could make all of the agreement in the deaf arm. These are times on one recorder and do not tell what a whale heard or used.
- **Not shown:** that whales never follow. Following of a fifth or less would mostly be missed.
- **This page stays among the failed theories** because the prediction, more agreement after hearing, was not met. The question itself is open.
- **What the shared part is, we do not know.** It may be activity, an earlier exchange that both whales still follow, or adjustment while calling.
- **Labels.** A whale split into two labels adds agreement only to the heard arm. One coda credited twice adds it to the other arm. Pairs with every gap within 5 ms were left out (5 and 6), and 10 ms gives the same verdict.
- **Hearing is inferred** from times on one recorder. In 1,251 of the 1,763 pairs one of the two whales wore the tag. For those alone the difference is −0.098 (−0.305 to +0.187).
- 2 March 2015 supplies 133 of the 329 deaf pairs.

## Next decisive test

New encounters with tags on both whales. Compare B's coda within 2 s of A's end with codas started before A's second click, at equal distance in time from A's **start**. About 330 deaf pairs on at least nine dates with five or more were too few to find a share of .3 in 80% of worlds, so plan for more. As @solucas1 suggested, make the **first gap** of pairs begun less than 0.1 s apart the main score of the control, because there both whales have least time to adjust. Fix the kinds by shape and by label before scoring, and ask that both agree. If quick heard pairs still agree no more than these, retire tempo following after a coda.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, field recordings by the Dominica Sperm Whale Project. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas. No rows are republished.
