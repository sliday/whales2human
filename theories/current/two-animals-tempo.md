# T-2307 · Undecided: the shared tempo of two voices is not one whale under two labels throughout an exchange, and nothing marks 15 s as its range

**First question, verdict by the rule fixed in advance: undecided.** One of two checks passed. The other had too few days to tell. So the test excludes one whale that carries both labels throughout an exchange. It does not exclude single wrong labels inside a pair of voices that is two whales.

**Second question, added after a [review](https://github.com/DenisSergeevitch/whales2human/pull/2307#pullrequestreview-PRR_kwDOWam1Nc8AAAABgovKYQ): the rule fixed in advance says the closeness ends near 15 s, and that verdict does not hold.** It rests on small dates and on a way of sorting codas that mixes rhythms. On the four dates that hold four fifths of the codas, two voices keep moving apart in tempo beyond 45 s.

[T-1866](tempo-agreement-scale.md) and [#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068) found that codas under two caller labels are closer in tempo when they lie within 15 s than when they lie further apart in the same exchange. Both left one rival open: one whale credited with two labels would give the same picture with no second animal. This test counts the step again, only where the two codas cannot come from one whale.

- **The test certifies nearly all pairs of voices as two whales.** Voices that somewhere call at the same time make up 6,652 of the 7,346 near pairs (91%). There the step is +0.053, against +0.040 for all pairs (175 pairs of voices, 14 dates, p = .0005). One whale does not make two codas at once. So one whale under two labels throughout an exchange could sit in at most 9% of near pairs, and the step would take 54% to 77%. The argument rests on these shares. The two steps are nearly the same pairs and are not two measurements.
- **Scattered wrong labels would have to be many.** A voice of the tag wearer cut in two at random gives a step of +0.052. To reach +0.040, 77% of near pairs would have to be one whale. With every voice cut in two the step is +0.074 ([controls](../../experiments/two-animals-tempo/controls.txt)), and the share needed is about 54%. Ten per cent wrong labels, planted, give +0.012.
- **Where the two codas also differ in body size, the data cannot tell.** The step is +0.066, with a range from −0.020 to +0.170 on six dates (p = .027). This check finds a real step of this size in only one world in seven.
- **The size of the step depends on the way of sorting codas by rhythm.** Seen after the score: it runs from +0.014 to +0.043 over six ways of sorting, and one of them no longer passes. The class fixed in the plan puts two rhythms in one group, so part of its step is "codas close in time have the same rhythm".
- **The closeness has no edge at 15 s.** Two voices are closer in tempo within 15 s than 15 to 45 s apart (+0.062, p = .0015). On the large dates they are further apart again beyond 45 s, by as much. A shared tempo that wanders over a minute or so gives this picture.
- **This is not an answer.** The tempo of two animals varies together over an exchange. Shared drift, shared activity and one whale following the other all remain. The p values test against no link at all between the voices, so they do not test against a shared drift.

@maxim-k with Claude Code (Fable 5.2, plan drafted on Opus 5.6) · [#2307](https://github.com/DenisSergeevitch/whales2human/pull/2307) · 2026-12-23 · exploratory, every date has an earlier score in this repository · [Plan, public before the score](../../experiments/two-animals-tempo/plan.md) · [controls](../../experiments/two-animals-tempo/controls.txt) · [output](../../experiments/two-animals-tempo/output.txt) · [after the score](../../experiments/two-animals-tempo/posthoc.txt) · [replay](../../experiments/README.md#two-animals-tempo)

## The measure

A **coda** is a short pattern of clicks. Its tempo here is the mean gap between clicks, set against other codas of the same rhythm (T-1866's measure). For each coda the test takes another voice of its exchange and measures two distances in tempo: to that voice's codas over 15 s away, and to its codas in the 15 s before. The **step** is the first minus the second. It is positive when the two voices are closer in tempo at the same moment. Both distances use the same voice, so the partner does not change with the time apart. Dates count equally.

Data: the Dominica table of 2014 to 2016 with revised caller labels ([S19A](../../SOURCES.md#s19a-retagged-deployment)). It holds 3,527 codas on 14 dates, with one copy kept of each call that two tags recorded.

## Two ways to be sure of two whales

| Arm | Which pairs of codas count | What it rules out |
| --- | --- | --- |
| `ALL` | Any two caller labels | Nothing. This is the earlier result |
| `OVERLAP` | The two labels have codas that run at the same time somewhere in the exchange, at least two clicks of each inside the other | One whale carrying both labels throughout an exchange |
| `SIZE` | The two codas differ by at least 0.3 ms in the spacing of pulses inside their clicks, which grows with the size of the whale, and both have clean measurements | Also a single wrong label |

## Result

Near is up to 15 s before, far is over 15 s away. The range comes from 1,999 draws of whole dates. For p, the program turns each voice's tempos along its own codas, so its own drift stays and the link between voices goes.

| Arm | Dates | Codas | Near pairs | Step | 95% range | p | Dates over 0 | Codas equal |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| `ALL` | 14 | 2,347 | 7,346 | +0.040 | +0.009 to +0.072 | .0005 | 9 | +0.029 |
| **`OVERLAP`** | 14 | 2,175 | 6,652 | **+0.053** | +0.021 to +0.092 | .0005 | 11 | +0.037 |
| **`SIZE`** | 6 | 236 | 506 | **+0.066** | −0.020 to +0.170 | .027 | 4 | +0.019 |
| Both | 6 | 220 | 462 | +0.066 | −0.018 to +0.171 | .025 | 4 | +0.021 |

The last column counts the codas of every date with at least one scored coda. The other columns use only the dates with at least 10. For `SIZE` that is nine dates against six.

- **By the rule:** `ALL` and `OVERLAP` pass, with a range over zero and p ≤ .05. `SIZE` does not, because its range includes zero. It is not small either: the rule for "labels may explain it" needed a third of `ALL` or less. That gives the verdict undecided.
- **`OVERLAP` holds without any one date:** +0.038 to +0.059.
- **The older table agrees.** [S01](../../SOURCES.md#s01-dominica-dialogues) lists the same recordings: `ALL` +0.045, `OVERLAP` +0.058 (+0.026 to +0.096, p = .0005, 130 pairs of voices). This checks the handling of the tables. It is not a second sample.
- **A fifth arm gave no reading.** Pairs of labels that never overlap and have the same pulse spacing are where one whale under two labels would sit. Only one date had ten such codas.

## What the controls said before the score

All of this used planted or made data. The branch held it before the program scored a real arm.

- **A voice cut in two** gives a step of +0.051 in this run and +0.052 in the scoring run, for the voices of tag wearers. The cut is random, so two runs differ. For all voices this run gives +0.074. Of the wearers' false pairs 0.1% pass `SIZE`, and none can pass `OVERLAP`.
- **Ten per cent wrong labels,** planted in worlds with no link between voices, give `ALL` +0.012, `OVERLAP` +0.007 and `SIZE` −0.002.
- **A shared tempo of the reported size,** planted between all voices: `ALL` finds it in 80% of worlds, `OVERLAP` in 72% and `SIZE` in 14%. So the plan says, from before the score, that a miss in `SIZE` does not count for wrong labels.
- **With no link,** each arm passes in 4 to 6% of worlds.

`OVERLAP` has one weak point, which the plan names: inside a pair of voices that is truly two whales, single codas may still carry the wrong label. `SIZE` is the guard against that.

## Trying to break it

Chosen after the score.

- **Another way to sort codas by rhythm.** Tempo counts within a rhythm class. The plan takes T-1866's class: the number of clicks and which gaps exceed 1.5 times the coda's median gap. A coda of five clicks has four gaps, so that median is the mean of the two middle ones. The recount showed that this choice matters.

  | Tempo set against codas of the same | `ALL` | `OVERLAP` | `SIZE` |
  | --- | --- | --- | --- |
  | Class of the plan | +0.040, p .001 | +0.053, p .0005 | +0.066, p .028 |
  | Class by the lower middle gap | +0.014 (−0.007 to +0.039), p .069 | +0.020 (−0.005 to +0.057), p .051 | +0.061, p .014 |
  | Class by the upper middle gap | +0.043, p .001 | +0.057, p .0005 | +0.084, p .004 |
  | Coda type listed in the table | +0.023 (+0.009 to +0.042), p .0005 | +0.023 (+0.007 to +0.043), p .0005 | +0.028 (+0.007 to +0.061), p .027 |
  | Number of clicks | +0.041, p .0005 | +0.051, p .0005 | +0.086, p .003 |
  | Nothing, raw tempo | +0.037 (−0.001 to +0.080), p .005 | +0.049, p .004 | +0.102, p .003 |

  `OVERLAP` is at or over `ALL` in five of the six rows. With the coda types of the table it is just under, +0.0226 against +0.0231. The reading on labels does not move, since it rests on the share of certified pairs.

  **The class of the plan mixes rhythms.** Its largest group, five clicks with no long gap, holds 2,375 codas of four listed types: 1,725 `1+1+3` (mean tempo +0.25 against the group), 407 `5R1` (−0.95), 136 `5R2` (−0.52) and 86 `5R3` (+0.40). The spread of tempo over all codas is 0.45. So two codas of this group can be far apart only because one is `1+1+3` and the other `5R1`. The review found this, and our count agrees. The coda types of the table do not have this fault. They have another: `5R1`, `5R2` and `5R3` differ by duration, which is tempo. The step itself does: with the lower middle gap neither arm passes. With the coda types of the table it is half as large and steadier, positive on 13 of 14 dates, and there all three arms pass. No row comes from the plan, so none changes the verdict.
- **A stricter certificate.** One stray overlap could certify a pair by mistake. With at least 2, 3 and 5 overlaps the step is +0.079, +0.059 and +0.027 (+0.005 to +0.045, 8 of 9 dates), each at p = .0005.
- **Voices that never overlap tell nothing:** −0.014 (−0.116 to +0.072, six dates). The range is wide and still includes +0.05. The review shows that the value moves with the way the certificate is drawn: +0.066 when only pairs of a wearer and another voice can be certified, +0.001 when the two codas must start at least 0.1 s apart. So this row does not show where one whale under two labels would sit.
- **Checks of the certificate, from the review.** Of 681 pairs of codas that certify a pair of voices, 8 match a shifted copy of the other coda, and 5 share three or more clicks within 5 ms. Without them `OVERLAP` is +0.052 and no pair of voices loses its certificate. With starts at least 0.1 s apart `OVERLAP` is +0.030 with a range that includes zero, mostly because sw119 falls under 10 codas. We did not recount these.
- **`SIZE` misses most pairs of whales, from the review.** Of clean pairs of codas that overlap in time, which are two whales, 16% differ by 0.3 ms or more and half differ by less than 0.1 ms. So codas of the same pulse spacing are not a place where one whale is likely.
- **`SIZE` on its own codas.** On the 248 codas that have a `SIZE` step, codas counted equally, the step is +0.037 over all pairs and +0.019 over pairs certified by size. That difference of −0.017 is 1.5 times its spread under rotation. So about half of the step could be missing in the certified pairs, or none.
- **`SIZE` leans on small dates.** The largest, sw061 with 127 codas, gives +0.001. The 10 codas of sw119 give +0.296.
- **Without pairs less than 1 s apart** `ALL` is +0.038 (p = .0045) and `OVERLAP` +0.053 (p = .001). `SIZE` falls to +0.022 (p = .15, five dates).
- **A window of 5 s:** `ALL` +0.045, `OVERLAP` +0.047 (both p ≤ .0015). Without pairs less than 1 s apart both fall to +0.018 (p = .10). The 5 s step rests on near-simultaneous codas, as the review of #1866 found. The 15 s step does not.

## A recount

A second agent wrote [check.py](../../experiments/two-animals-tempo/check.py) from the plan text alone. It saw neither the scorer nor any output, and used the standard library only.

- **`ALL` and `OVERLAP` agree in every digit:** +0.03975 and +0.05251, on the same 2,347 and 2,175 codas and the same 7,346 and 6,652 near pairs.
- **`SIZE` differs through a rule the plan left open.** Pulse spacing lies on a grid of 1/120 ms. So 30 codas have a range of exactly 0.15 ms, and 76 pairs differ by exactly 0.3 ms. The recount lets such a tie pass: +0.063 on 241 codas. The scorer compares binary numbers, where a tie can fall either way: +0.066 on 236 codas. With every tie failing it is +0.066 on 224 codas. The verdict is the same in all three.
- **Corrected after the recount:** the column of near pairs counted all dates for `SIZE`, 532, beside codas of the six dates that count. It now shows 506. No step changed.

## Second question · Does the closeness end near 15 s, or go on across the exchange?

Added after the [review](https://github.com/DenisSergeevitch/whales2human/pull/2307#pullrequestreview-PRR_kwDOWam1Nc8AAAABgovKYQ) by @siriusfreak. [Plan](../../experiments/two-animals-tempo/plan.md#second-question-after-the-review--does-the-closeness-end-near-15-s-or-does-it-go-on-across-the-exchange) and [control results](../../experiments/two-animals-tempo/scale-controls.txt) were on the branch before the score · [output](../../experiments/two-animals-tempo/scale-output.txt) · [after the score](../../experiments/two-animals-tempo/scale-posthoc.txt).

The first question compares "within 15 s" with "over 15 s away". Two readings give that step:

- **Drift.** The tempo of both voices drifts over the whole exchange. Codas far apart differ more, at any distance.
- **Short range.** The voices share what changes over about 10 s. Beyond that the closeness is gone.

The review removed one straight line per exchange and showed that this cannot tell them apart. This test measures the distance in tempo at three lags instead: **near** (up to 15 s), **middle** (15 to 45 s) and **far** (over 45 s). The **short step** is middle minus near. The **long step** is far minus middle. Only a coda with a partner voice in all three bands counts, so both steps use the same codas: 1,494 codas on 11 dates, all in exchanges longer than 45 s. Drift gives a long step above zero. Short range gives none.

### What made worlds said before the score

Each world has no link between voices, plus one shared series per exchange, sized to give the step of the first question.

| Shared series | Short step | Passes | Long step | Passes |
| --- | ---: | ---: | ---: | ---: |
| Changes over 10 s | +0.041 | 50% | +0.010 | 8% |
| Changes over 60 s | +0.041 | 54% | +0.034 | 42% |
| A straight line over the exchange | +0.030 | 30% | +0.076 | 83% |
| None | +0.002 | 3% | −0.002 | 4% |

The plan asked for at least 80% in the third row and at most 10% in the first, so the long step can be read. The short step is weak: a miss says nothing.

### Result

Voices that overlap in time (`OVERLAP`), class of the plan, dates equal.

| Step | Value | 95% range | p | Dates over 0 | One date out |
| --- | ---: | --- | ---: | ---: | --- |
| **Short**, middle minus near | **+0.062** | +0.021 to +0.123 | .0015 | 9 of 11 | +0.036 to +0.070 |
| **Long**, far minus middle | **+0.016** | −0.021 to +0.063 | .24 | 7 of 11 | −0.002 to +0.025 |

- **By the rule: short range.** The short step passes. The long step does not, it is under a third of the +0.076 of a straight line, and its range ends below that value.
- **All pairs of labels agree:** short +0.068 (p = .0005), long +0.012 (p = .34).
- **The older table agrees less.** S01, same recordings: short +0.061 (p = .002), long +0.032 (−0.007 to +0.080, p = .093).

### Trying to break it

Chosen after the score. No row changes the verdict of the rule. Together they show that the verdict is not safe.

| Reading | Codas | Short step | Long step | Long / short |
| --- | ---: | --- | --- | ---: |
| Dates equal, the rule | 1,494 | +0.062, p .0015 | +0.016, p .24 | 0.26 |
| Codas equal | 1,494 | +0.030 (+0.017 to +0.052), p .0005 | +0.017 (−0.011 to +0.030), p .018 | 0.56 |
| The four largest dates | 1,203 | +0.025, p .0005 | +0.026, p .0015 | 1.05 |
| The other seven dates | 291 | +0.054, p .002 | −0.019, p .79 | −0.36 |
| Coda types of the table, dates equal | 1,494 | +0.025 (+0.002 to +0.055), p .014 | +0.020 (−0.017 to +0.055), p .083 | 0.81 |
| Coda types of the table, codas equal | 1,494 | +0.016 (+0.007 to +0.031), p .0005 | +0.025 (+0.001 to +0.038), p .0005 | 1.53 |
| Coda types of the table, four largest dates | 1,203 | +0.016, p .003 | +0.031, p .0005 | 1.97 |
| Pairs of the same listed type only | 785, 7 dates | +0.022 (+0.008 to +0.038), p .022 | +0.010 (−0.000 to +0.022), p .19 | 0.43 |

- **Small dates carry the verdict.** Dates count equally under the rule. The 10 codas of sw115 have a short step of +0.319 and weigh as much as the 702 of sw061.
- **The four largest dates say the opposite.** sw061, sw078, sw085 and sw090 hold 1,203 of the 1,494 codas. Each has a long step above zero, from +0.021 to +0.036, and together it is as large as the short step. In the made worlds the long step on these dates is 0.14 of the short one for a 10 s series, 0.96 for a 60 s series and 3.9 for a straight line. The data give 1.05.
- **The cleaner sorting leans to drift.** With the coda types of the table the long step is nearly as large as the short one under the rule, and larger with codas equal. The made worlds use the class of the plan, so their ratios are only a rough guide here.
- **Pairs under 1 s apart do not matter:** without them +0.062 and +0.016.
- **What stays in every row:** two voices are closer in tempo within 15 s than 15 to 45 s apart. The short step is above zero in all eight readings.

**Reading.** The closeness does not stop at 15 s. Where most of the codas are, the distance in tempo keeps growing with the time apart, at least to beyond 45 s. A shared tempo that wanders over a minute or so fits the large dates. A link of 10 s alone does not fit them, and a straight line alone does not fit the class of the plan. This supports the review: the step of the first question is covariation over the exchange, with no scale of 15 s. A slow shared change needs no whale to answer another.

### A recount of the second question

A second agent wrote [scale_check.py](../../experiments/two-animals-tempo/scale_check.py) from the plan text. It saw neither `scale.py` nor any output. It takes rows, tempo and the overlap test from the first recount, `check.py`, and counts bands, units and averages in new code, with the standard library only. **Both steps agree in every digit:** short +0.06199 and long +0.01617 on 1,494 codas of 11 dates for `OVERLAP`, +0.06806 and +0.01154 on 1,579 codas for `ALL`, and every date alike. The readings chosen after the score have one program only.

## Limits

- **Reused recordings.** All 14 dates have earlier scores in this repository, and the result under test was public. No new observation.
- **Two whales, not which whales.** The certificates say the voices differ. They do not name them, and do not show that one heard the other.
- **Not all pairs.** Voices that overlap are whales calling together. The step among them need not be that of whales in general.
- **`SIZE` is thin.** Pulse spacing passes the quality limit in 1,212 of 1,294 codas of the wearer and in 1,424 of 2,233 of other voices. Few near pairs have two clean codas of different size.
- **The table is a partial annotation.** A missing coda is not silence, and a missed overlap makes a pair of voices look uncertified.
- **The second question describes long exchanges.** A far band exists only in exchanges longer than 45 s. Four dates hold four fifths of its codas, so "the large dates" means four days at sea, and a range from draws of dates says little about them.
- **Its sharpest rows were chosen after the score.** Codas counted equally, the four largest dates and the coda types of the table were all read after the verdict of the rule. They are reasons to doubt that verdict. They are not a second test.
- **Earlier tests of direction failed.** [T-34](../failed/rubato-following.md) found that a coda not yet heard matched better than the one just heard.

## What would settle it

- **For labels:** callers placed by direction or by a second synchronized tag, so that every coda has a source that does not depend on the annotator. Stereo audio exists for one of these tags ([T-914](stereo-caller-label.md)).
- **For the size of the step:** one way of sorting codas by rhythm, fixed before the score, on recordings not used here. The coda types of the table are the natural choice.
- **For the range of the closeness:** the three bands with codas counted equally and the sorting fixed in advance, on exchanges of several minutes in recordings not used here. A long step near zero there would bring back a short range. A long step as large as the short one would confirm a slow shared change.
- **For the question of the project:** the same step on such recordings, then a forecast of one whale's next tempo from the other's last coda beyond its own previous coda. That is the test T-34 ran on labels alone.
