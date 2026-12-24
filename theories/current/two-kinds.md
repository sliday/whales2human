# T-1783 · Do coda "vowels" jump or slide with depth?

**A rule fixed beforehand passed narrowly in other whales: within a coda type, `a` codas made deeper had a higher loudest frequency.** We first saw this in three tagged whales, then tested six others. The slope equals about 9% from 10 to 100 m (3 to 16%). The shallow end of the test rests mostly on one ascent of one whale, and with bouts ended by a pause of 10 s shallow and deep codas come almost always from different bouts. So anything that differs between bouts could play a part. At 30 m and deeper the rise is undetermined. Our list of whales left out three by mistake. With them the rule passes too (+0.055, +0.025 to +0.085). **Whether clicks jump or slide between `i` and `a` stays undetermined.**

2026-12-22 · exploratory, on reused recordings · @solucas1 with Claude Code · [#1783](https://github.com/DenisSergeevitch/whales2human/pull/1783) · [First plan](../../experiments/two-kinds-plan.md) (4e09c530f) and [follow-up plan](../../experiments/two-kinds-follow-plan.md) (480f83fec), each committed before its score · [Output](../../experiments/two-kinds-output.txt) · [Replay](../../experiments/README.md#t-1783-two-kinds)

## The question

[Beguš et al. 2025](https://doi.org/10.1162/OPMI.a.252) sort coda clicks into two classes. A click is `i` if a peak finder returns two or more spectral peaks between 1 and 10 kHz, otherwise `a`. They call the two patterns "recurrent and discrete". A count of peaks is discrete whatever the sound does. `a` is common at depth and `i` near the surface ([T-345](ship-noise-vowel-audit.md)). [T-1065](spectrum-depth.md) and [T-1572](caller-depth.md) also show that the label follows depth. All three use the labels as given. So the two classes could be one sound that slides as the whale sinks, cut in two by the count.

## First test: undetermined

We placed each click on a line from the whale's own surface sound (under 5 m, score 0) to its own deep sound (30 m and deeper, score 1). Then we looked where the score changes. Two kinds predict few clicks between .3 and .7. A slide predicts many.

| Whale | Range | Clicks, codas, bouts | In the middle | Two kinds predict | A slide predicts |
| --- | --- | --- | ---: | ---: | ---: |
| ATWOOD | 21 to 43 m | 102, 19, 8 | 18.6% | 5.2% | 36.8% |
| FORK | 21 to 27 m | 65, 13, 4 | 80.0% | 0.3% | 67.8% |
| PINCHY | 16 to 21 m | 45, 9, 3 | 64.4% | 2.4% | 54.5% |

The index K, 0 for two kinds and 1 for a slide, is **0.94 (95% 0.54 to 1.23)**. The rule asked for a lower end above 0.6 and no whale on the other side. ATWOOD leans to two kinds, so the verdict is **undetermined**.

FORK and PINCHY look like a slide. But the clicks in the middle are nearly all labelled `a`: 97 of 100 by hand, none `i`, 3 without a label. They do not lie between `i` and `a`. They are `a` clicks that differ from the deep `a`. Our line mixed two things, the class and the depth.

## Follow-up: does the `a` sound rise with depth?

In the three whales the loudest frequency of `a` codas rose with depth inside each coda type. We fixed a test for the wearers not used so far and scored it once. The slope is the change in ln(frequency) for one unit of ln(1 + depth / 10 m), with one level for each tag and coda type. `a` here is the label a person gave (`handv`), not the peak count.

| Whale | Days | `a` codas | Their depth | Slope |
| --- | --- | ---: | --- | ---: |
| JOCASTA | 24 April 2014, 12 May 2016 | 47 | 8 to 328 m | +0.072 |
| TBB | 29 April 2014, 1 and 7 April 2015 | 47 | 8 to 268 m | +0.021 |
| SAM | 1 April 2015 | 38 | 42 to 208 m | +0.078 |
| FRUIT | 16 April 2014 | 26 | 65 to 455 m | +0.069 |
| LAIUS | 10 April 2015, 13 May 2016 | 20 | 2 to 107 m | +0.023 |
| SOPH | 10 April 2015 | 14 | 58 to 222 m | +0.007 |
| **Weighted mean** | | **192** | | **+0.053 (95% +0.017 to +0.089)** |
| Known whales: ATWOOD, FORK, PINCHY | 2, 26 and 31 March 2015 | 401 | 3 to 244 m | +0.040, +0.090, +0.085 |

The rule asked for an interval above 0, a mean of at least 0.036 and at most one whale below 0. All held: **repeats**. On made-up sound this rule passed in 0.7 to 1.8% of tables with no rise. It passed in 62 to 79% with a rise of 0.072. LADYO was in the plan, but its seven codas span too little depth to count. The interval leaves out one whale at a time: with n slopes, the mean without whale j is Tj, the variance (n − 1)/n · Σ(Tj − their mean)², and the limits T ± t(.975, n − 1) · its root. The weights are set anew each time.

**Three whales were left out by mistake (after the score, found in a [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1783)).** The plan says "every other wearer" with manual `a` codas and a depth file. We had typed the list by hand and did not compare it with the data. TWEAK, SOURSOP and NALGENE were missing. We wrote down no reason and know of none. It happened before the sound of any of the new whales was read, and the files of the three had not been downloaded. A new program takes the list from the data. The planned result above stays as it was scored.

| Whale | Day | `a` codas | Their depth | Slope |
| --- | --- | ---: | --- | ---: |
| TWEAK | 19 March 2015 | 13 | 9 to 270 m | +0.079 |
| SOURSOP | 16 April 2014 | 10 | 39 to 177 m | −0.012 |
| NALGENE | 19 March 2015 | 4 | 172 to 269 m | each of another type, no slope |
| **Eight whales, weighted mean** | | **215** | | **+0.055 (95% +0.025 to +0.085)** |

The same rule again says "repeats", with one whale below 0, which it allows. It also says so without any one whale (+0.046 to +0.060), and with whales that share a day as one group (+0.055, +0.027 to +0.083). At 30 m and deeper it is +0.030 (−0.002 to +0.061), in descents alone +0.021 (−0.019 to +0.061), both undetermined.

**The verdict depends on few codas (after the score, found by the independent check).** This part is about the six planned whales. JOCASTA has the most depth range and a third of the weight. Three of her codas lie above 30 m, all from one ascent within 10 s. Without them her slope falls from +0.072 to +0.021 and the mean to +0.036 (+0.002 to +0.070). That is just under the planned 0.036, so the rule says undetermined. Of 41 bouts, leaving out either of two changes the verdict: that one gives +0.029 (−0.016 to +0.074), one of TBB +0.048 (−0.007 to +0.102).

With the three added whales the rule holds without JOCASTA's three codas: +0.038 (+0.008 to +0.067). It does not hold without her whole day of 24 April 2014: +0.036 (−0.0004 to +0.073), or +0.031 (−0.013 to +0.075) in the six planned whales. Of 47 bouts, leaving out one of three changes the verdict. For two of them that is because a second whale then falls below 0. For the third, on that same day, the mean is +0.035 (−0.003 to +0.073).

**Where the shallow end comes from (after the score, found in the same review).** Most codas above 30 m are of a type and tag with no deeper one, so they say nothing about shallow against deep. In the six whales only one group of like codas crosses 30 m: JOCASTA's `1+1+3` of 24 April 2014, two codas from one ascent against 17 deeper ones. This group carries 75% of the summed products of depth and frequency, its two shallow codas alone 56%. With the three whales it is 66%, and a second group appears: one coda of TWEAK at 9 m against two deeper. With a bout ended by a pause of 10 s, 93% of the contrast in depth within groups lies between bouts, 94% with the three. **Inside bouts the rise is undetermined, and the picture depends on that limit** (corrected after a note by @DenisSergeevitch):

| Pause that ends a bout | Contrast between bouts | Weighted slope inside bouts, six whales | Whales above 0, of six | Of eight |
| --- | ---: | ---: | ---: | ---: |
| 10 s | 93% | +0.073 (−0.093 to +0.239) | 3 | 3 |
| 20 s | 88% | +0.090 (−0.017 to +0.196) | 4 | 4 |
| 30 s | 83% | +0.079 (−0.003 to +0.161) | 5 | 5 |
| 60 s | 74% | +0.046 (−0.044 to +0.135) | 4 | 4 |
| 120 s | 68% | +0.056 (+0.003 to +0.109) | 5 | 5 |
| 300 s | 20% | +0.057 (+0.007 to +0.108) | 5 | 5 |

At 120 s and 300 s the six planned whales meet the planned rule (lower end above 0, mean at least 0.036, five of six above 0). They also do if only the five with enough depth range count. These limits were tried after the score, so this is no new pass. Only with the three added whales does every one of these intervals include 0. Depth changes little inside bouts, so these slopes are rough. The planned test counts a whale only with enough depth range. Inside bouts one of the six has it at 10 s, three at 20 s (then +0.116, −0.085 to +0.317), four at 30 s (then +0.087, −0.011 to +0.185) and five from 60 s on. With three whales, leaving one out leaves two, and no two weights can both stay under a third. The program then gives each of the two half the weight. With weights by depth range instead it is about −0.08 to +0.31, in line with the −0.081 to +0.313 of a recount by @YevgeniyMovsesov. State, company, the fit of the tag or noise may also differ between bouts, and the checks on speed and time below do not remove that.

**All nine whales together (after the score)** give +0.065 (+0.039 to +0.092), and +0.033 (+0.013 to +0.054) at 30 m and deeper. With TWEAK and SOURSOP it is +0.064 (+0.039 to +0.090) and +0.032 (+0.015 to +0.048). This holds the three whales that gave the idea, so it is no second test.

The medians show the same over all nine whales and LADYO (after the score):

| Depth | `a`, loudest frequency | Codas, whales | `i` | Codas, whales |
| --- | ---: | ---: | ---: | ---: |
| 0 to 5 m | 5.2 kHz | 8, 4 | 4.0 kHz | 142, 6 |
| 5 to 10 m | 5.7 kHz | 34, 5 | 3.8 kHz | 73, 5 |
| 10 to 20 m | 5.8 kHz | 105, 5 | 3.7 kHz | 88, 5 |
| 20 to 30 m | 6.1 kHz | 18, 3 | 3.7 kHz | 9, 2 |
| 30 to 50 m | 6.3 kHz | 32, 5 | 4.9 kHz | 2, 2 |
| 50 to 100 m | 6.5 kHz | 146, 10 | 6.9 kHz | 2, 2 |
| 100 to 200 m | 6.7 kHz | 194, 9 | 6.6 kHz | 21, 5 |
| over 200 m | 6.9 kHz | 63, 8 | 7.1 kHz | 6, 1 |

`i` does not rise with `a` down to 30 m. There its slope is negative in all three whales with enough codas. An `i` click has two peaks, and which of them is louder can switch, so read this column with care. This was not planned.

The authors report one correlation of depth with the spectral peak over both classes (r = .59) and expect it from an air sac that shrinks under pressure. More `a` at depth would give such a correlation alone. Our test holds the class and the coda type fixed. They also cite Thode et al. 2002, who saw peaks that shift with depth in the echolocation clicks of diving sperm whales. We did not read that paper.

## What we tried against it

- **Depth range.** At 30 m and deeper the mean of the six is +0.033 (−0.004 to +0.071). The rise is clearest where shallow codas take part. On `5R1` alone (after the score), all of them deep, it is +0.027 (−0.030 to +0.084). `1+1+3` alone leaves two whales, too few for an interval that says anything.
- **Uneven whales.** TBB, LAIUS and SOPH show little. Equal weights give +0.045. Without any one whale the mean stays between +0.043 and +0.060 and its interval above 0.
- **Another measure.** The frequency centroid gives +0.042 (+0.013 to +0.072). SOPH is then below 0.
- **Shared days (after the score).** TBB and SAM carried tags on 1 April 2015, LAIUS and SOPH on 10 April 2015. With each pair as one group the mean is +0.052 (+0.009 to +0.096).
- **JOCASTA's clock (after the score).** The authors left her out of their depth correlation because her codas were partly misaligned in time. They do not say on which tag. With the clock of either tag moved by up to 60 s the mean stays between +0.043 and +0.056 and its interval above 0.
- **Dive direction (after the score).** With vertical speed held fixed: +0.049 (+0.020 to +0.078), five whales. In descents alone: +0.024 (−0.023 to +0.071). Of the 192 codas 157 come in descents. Of the 35 in ascents, 20 are from JOCASTA, and no other whale has enough of them for a slope. So depth and direction are not well separated.
- **Runs of alike codas (after the score).** With the sounds rotated and flipped inside each tag and type, so that their order is kept, p = .0004. With the three added whales it is .0004, and .03 without JOCASTA's `1+1+3` of 24 April 2014.
- **Surface echo (after the score).** The columns are 234.375 Hz apart, which implies a window of about 4.3 ms. In whales less than about 3.2 m down the echo from the surface falls inside it. In the first test that holds for 56 of the 113 `i` codas at the surface end. In the follow-up three codas are above 5 m, and without them the mean does not change.
- **Time and loudness (after the score).** With time in the record held fixed inside each cell: +0.064 (+0.016 to +0.112), five whales. With loudness held fixed: +0.054 (+0.009 to +0.100), five whales.
- **Labels (after the score).** Where the automatic label is `a` too: +0.060 (+0.017 to +0.102), five whales.
- **FORK on two other days:** +0.126 on 52 codas.
- **The first test.** Middle limits of .25 to .75 or .35 to .65, ends at 3 and 40 m, one value per coda and codas without first clicks all stay undetermined. A wider range (chance .1 to .9) or leaving out ATWOOD gives "slide". An axis borrowed from the other whales fails: the ends then overlap and only two whales remain. Only 60 of the 212 range clicks belong to codas with no other coda over them. Of those, 28, 72 and 70% are in the middle.
- **Blurred clicks.** In FORK, 90% of the clicks in the middle lie further from both end sounds than most end clicks do. They are not a mix of the two ends. In ATWOOD and PINCHY it is 0 and 14%.
- **Second program.** Written separately with pandas. It returns K = 0.938 and all slopes to four decimals. By other methods, the range clicks fit the local mean better than a mix of the two ends (1.4 log units a click, 0.6 to 2.2, driven by FORK and PINCHY), and the mean slope is +0.056 (+0.027 to +0.086). The second mean is a method chosen after the score.

## Are there two kinds after all?

Perhaps. From 5 to 20 m both classes occur. On an axis taken from other whales, 10 to 17% of clicks lie midway between the mean `i` and the mean `a` of the tag. In PINCHY and on FORK's second day there is a dip between two groups. This was seen after the score, and the scale uses the labels it would test. It fits a picture of two kinds of click, one of which drifts with depth. That needs its own test.

## What it does not show

- **It names no cause.** Depth, time in the dive and state change together. Pressure on an air sac is one reading. If the sac kept its shape and only its volume followed pressure, frequency would grow with the cube root of pressure, a slope of about 0.33. That is our own rough estimate. Our mean is about a sixth of it, single whales −4 to 38%.
- **It does not show that whales control the sound, or that they do not.** It says nothing about meaning or a listener.
- The tag sits on the caller. A distant whale may hear something else.
- Thirteen whales off Dominica, two of them with too little depth range to count, one team's spectra and labels, and recordings already used for other questions.

**Why it matters here.** Pages that compare `a` codas across depths, or forecast a spectral peak, should hold depth fixed. A change in the sound of `a` may be a change in depth.

## What would decide it

For jump or slide: clicks of both classes at one steady depth, on new tags, with an axis fixed on other whales. For the rise: new whales with many `a` codas of one type above 30 m and below, on the way down and up.

## Rules settled on the way

- The interval of the first test keeps the weight of each tag as in the data. The plan does not say so. With weights drawn anew @siriusfreak gets 0.46 to 1.40, also undetermined.
- The first plan says that checks 5 and 6 use "only" some codas. The program rebuilt the ends from them too, which left too few clicks for two of the three. We added the shares with the planned ends kept.
- In check 6 depth 60 s earlier replaces depth everywhere, ends included. Hardly any click then lies in the middle, and K says nothing.
- The four extra tags of check 8 went into the follow-up instead (all but sw103a, which has no labels).

## Revisions

2026-12-22, before publication. An independent check by a third agent recomputed the follow-up and found that its verdict rests on few shallow codas, that two pairs of whales share a day, and that the authors had set JOCASTA aside. The first draft said plainly that the sound rises. That was too strong. The planned programs and verdicts are unchanged.

2026-12-23, after the [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1783). Added the three whales left out of the list, where the shallow end comes from, the surface echo and the weights. The lead is weaker: it said that the sound itself seems to rise with depth. The planned programs, scores and verdicts are unchanged.

2026-12-23, after publication, from a note by @DenisSergeevitch in the [review](https://github.com/DenisSergeevitch/whales2human/pull/1783). The page said that inside bouts no rise shows. That held only for a limit of 10 s and was too strong. It now says undetermined and gives other limits. After a [recount by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2065) it also says that the six planned whales meet the rule at 120 s and 300 s, and how three whales are weighted at 20 s.

## How this came about

The questions and the first test were designed by a separate agent (Claude Fable 5.2), the follow-up by the agent that ran both. The same agent wrote both programs, so this is not an outside review.
