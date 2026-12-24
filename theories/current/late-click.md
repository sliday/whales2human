# T-1767 · Can you hear one click ahead that a hunting whale will stop?

**A little, and the link behind it held in a new whale.** A hunting sperm whale clicks with an even beat and pauses every minute or two. When a click comes 10 to 40% late, a pause follows 2.7 times as often as usual. When it comes on time or slightly early, half as often. The step from on time to 5 to 40% late points the same way in 147 of 148 tagged whales. As a forecast for places it has not seen, lateness adds little: the area under the curve goes from .713 to .733 (+.019, −.002 to +.039). Eight of 100 alarms are right, against one by chance and five without lateness. By our rule that forecast is undecided. **The link itself was then predicted for whales outside these data. One such sperm whale was found, and there a pause follows a late click 5.7 times as often as one on time (4.2 to 8.0).** Risso's dolphins lean the same way, undecided. **Pauses seem to be of two kinds:** announced by a late click, after long series and with a calm body, and abrupt ones, after shorter series with more turning.

2026-12-23 · exploratory, then one frozen prediction on a new whale · @boris-timofeenko · [#1767](https://github.com/DenisSergeevitch/whales2human/pull/1767) · follows [T-1762](https://github.com/DenisSergeevitch/whales2human/pull/1762) · [Plan](../../experiments/late-click/plan.md) in [94a0f50](https://github.com/boris-timofeenko/whales2human/commit/94a0f505c0d8c55f0ae5fad5734a1455f89a8189), before any forecast was scored, [second plan](../../experiments/late-click/plan-2.md) in [a3956c4](https://github.com/boris-timofeenko/whales2human/commit/a3956c4e6bd827f54ea7bd1a2aa5e282a31bf403), before a late gap was compared with a pause in the new records, [third plan](../../experiments/late-click/plan-3.md) in [561f7f1](https://github.com/boris-timofeenko/whales2human/commit/561f7f1a4acb8e52d445fe1cbb4ce78a23a03251), before any movement near a pause was measured, [fourth plan](../../experiments/late-click/plan-4.md) in [8aeb9f9](https://github.com/boris-timofeenko/whales2human/commit/8aeb9f922baa68cc927a3485fed1e1f039713d73), before pauses at the bottom were compared, [fifth plan](../../experiments/late-click/plan-5.md) in [0580629](https://github.com/boris-timofeenko/whales2human/commit/0580629b393dea94271d070a898b18a4b48e9ae5), before the length of a series was compared with depth · [Output](../../experiments/late-click/results/)

## Why ask

[T-1762](https://github.com/DenisSergeevitch/whales2human/pull/1762) looked back from pauses and found the last gap about 7% longer. A listener, whale or human, has to look forward. Pauses are usually read as moments when the whale moves its air back ([Isojunno and Miller 2018](https://doi.org/10.3389/fevo.2018.00200), after Wahlberg 2002). We found no earlier report that the beat gives the pause away.

## The planned forecast

148 tags, 3.3 million usual clicks, 31,321 pauses of 3 s or more ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). The baseline knows how long the whale has been clicking, how long it usually does, its depth, its pace and the spread of its last gaps. Whole places and years were held out.

*Corrected after a recount by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1767):* the plan says ten usual gaps behind each click. `score.py` asks for 21 and `check.py` for 20 and the current one. We had not said so. With ten gaps the second program gives a ratio of 3.8 in place of 3.9, over 33,226 pauses. The recount has the same triggers and pauses as ours for the published rule.

| Added to the baseline | Rise of the area (95%) | Gain in log loss, thousandths | Tags above zero, area |
| --- | ---: | ---: | ---: |
| **Lateness of the last two gaps** | **+.019 (−.002 to +.039)** | +0.42 (−0.52 to +1.20) | 74% |
| Placebo: lateness ten clicks earlier | +.000 | +0.01 (0.00 to +0.01) | 59% |

The plan asked for a sure gain, three quarters of the tags and a rise of .03. None of the three is met. The upper end lies above .03, so it is **undecided** and not refuted.

It helps in the Gulf of Mexico, off Norway and Dominica and in the tags without a listed place. It does harm off Delaware, New Zealand and in the Mediterranean, six or seven tags each. A model learned in one sea does not fit every other.

## The link itself

Explored after the score. The chance of a pause next is compared with that of the same tag, at the same length of series and the same depth.

| Latest gap against the five before | Share of gaps | Chance of a pause next, times the usual | Share of pauses |
| --- | ---: | ---: | ---: |
| 20 to 5% early | 19% | 0.5 to 0.6 | 10% |
| 5% early to 2% late | 44% | 0.45 to 0.52 | 21% |
| 2 to 5% late | 12% | 1.0 | 12% |
| 5 to 10% late | 9% | 1.8 (1.7 to 1.9) | 17% |
| **10 to 20% late** | 7% | **2.7 (2.6 to 3.0)** | 20% |
| 20 to 40% late | 4% | 2.7 (2.4 to 3.1) | 11% |
| 70 to 130% late, where lost clicks gather | 0.5% | 2.0 | 1% |

- **It is lateness and not any break of the beat.** Early clicks go with fewer pauses. Only gaps more than 20% short are near the usual again.
- **It is not lost clicks.** A lost click doubles a gap. Such gaps come before 1% of the pauses.
- **It is not only the end of a long series or depth.** Those are held constant here.
- The second program, planned, gives the same without holding anything: a pause follows 2.4% of late gaps and 0.6% of others, ratio 3.9 (3.5 to 4.7), above 1 in 146 of 148 tags.
- By sea the 5 to 40% late gaps stand at 1.2 in the Mediterranean and off Delaware, 1.7 off the Azores and 2.2 to 2.9 elsewhere. Gaps within 2% stand below 1 in all.

So 49% of the pauses come right after a gap that is 5 to 40% late, but such gaps are a fifth of all gaps. That is why the link is strong and the forecast weak: most late clicks mean nothing.

Measured against the whale's own jitter so far, lateness gives +.023 (+.001 to +.044). We tried that after the score, so it does not change the verdict.

## A new sperm whale, and two other kinds

This page had predicted: in tags outside S429C a pause follows gaps 5 to 40% late at least twice as often as gaps within 2%. We then looked for click times that are not in that list. The numbers in the table are such ratios.

| | Data | Pauses | Ratio (95%) | Last gap, end against middle |
| --- | --- | ---: | ---: | ---: |
| **Sperm whale sw17_196a**, tag on the nose, Azores | [Tønnesen and others 2020](https://doi.org/10.5061/dryad.tqjq2bvwg) | 429 | **5.7 (4.2 to 8.0)** | +12% |
| Risso's dolphins, 9 tags | [Arranz and others 2016](https://doi.org/10.1242/jeb.144295) | 777 | 1.8 (0.9 to 3.4) | +4%, longer in 8 of 9 |
| Sowerby's beaked whales, 2 whales | [Visser and others 2022](https://zenodo.org/records/6536875) | 42 | 3.8 and 31, no use | +19%, +20% |
| For comparison, the 148 tags seen before | S429C | 31,000 | 4.9 (4.3 to 5.5) | +6% |

**The prediction for sperm whales held** in the one new whale. Its clicks were marked by another team with another program. The shape is the same too: about half the usual chance after a click on time, three times after one that is 10 to 40% late. The second program finds the last gap longer than the one before in 74% of its pauses, ten gaps earlier in 49%. One whale supports the prediction. It cannot show that three quarters of all whales do this.

**Dolphins: undecided.** The rule asked for an interval above 1 and 8 tags of 10. The interval reaches down to 0.9, and 6 of 9 are above 1. It also asked for less than 2 at the upper end to say that they lack it, and that is not so either. The four tags with more than 100 pauses stand at 1.6, 1.7, 2.7 and 3.5. By signs it is 60% against 52%. If they have it, it is weaker than in sperm whales.

**Beaked whales: nothing can be said.** The two programs disagree on 42 pauses (43% against 59% by signs). The ratio of 31 comes from a handful of cases.

Tags 13 and 14 of the dolphin table are one record, number for number up to row 55,414. We noticed it by equal counts and left 14 out. Our plan says 10 tags. It is 9, the 777 pauses are right. Others who use that table should know.

## Air, or a change of mind?

Two plain readings of a late last click. *Air:* pressure in the nose is falling and the next click takes longer. *A decision:* the whale has begun a turn or a stroke and the click waits for it. In the second case the body should move more before the last click. We looked at 21 tags off Dominica that have both clicks and movement ([S06](../../SOURCES.md#s06-depth-and-posture)), 4,278 pauses against calm moments inside series at like depth.

| In the 2 s before the last click, planned | Change (97.5% over dates) | By the rule |
| --- | ---: | --- |
| Turning of the body | +3.3% (−0.6 to +7.5) | not moving yet, a rise of 10% is excluded |
| Jerk | +7.9% (+4.5 to +12.4), up in all 21 tags | undecided |

A second program without the compass finds a little more turning (+2.9 points of yes, +1.0 to +4.9). **So something small stirs before a stop, and no real turn.** A late click that no pause follows goes with no change of movement at all (+0.3% and −1.2%). Clicks do not simply wait for the body.

## Two kinds of pause

Looked at after the third score, pauses that a late click announces seemed to differ from abrupt ones, which follow an even click. But abrupt pauses are more common on the way down, where depth, movement and length of series all differ. So a fourth plan asked again at the bottom of the dive alone: at 80% or more of its depth, below 300 m, with less than 0.5 m/s up or down.

| At the bottom, announced against abrupt | Difference (97.5%) | Tags the same way | Second program |
| --- | ---: | ---: | ---: |
| **Turning in the 2 s before the last click, planned** | **−11.6% (−16.4 to −5.6)** | 17 of 20 | −12.3% |
| **Clicks in the series before, planned** | **+13.1% (+7.1 to +20.6)** | 53 of 76 | +14.5% |
| Length of the pause, no vote | −14.7% (−18.4 to −9.8) | 63 of 76 | |
| Jerk, no vote | −11.7% (−17.3 to −5.0) | 15 of 20 | |

**Both planned parts hold.** The phase of the dive does not explain them. 4,771 bottom pauses are announced and 1,288 are abrupt. Counting gaps from 5% early to 2% late as abrupt changes little.

A plain story seemed to fit. An *announced* pause is routine: a long series, a calm body, a click that comes late, a short stop. That is what a refill of air would look like. (The fifth plan below does not bear this out.) An *abrupt* pause cuts a shorter series in full beat while the body turns more, and lasts longer. Something else may have called for it. The story is ours. The data show the two kinds and not their causes.

These are the tags that gave the idea. The plan takes out a rival and does not add new whales.

## Are the announced pauses for air? Not shown

Pressure squeezes the air that drives the clicks. If announced pauses are refills, their series should shorten with depth more steeply than those before abrupt ones. A fifth plan asked for that over all phases of the dive below 100 m, 14,429 announced and 4,238 abrupt pauses. The figure is the slope of ln clicks on ln pressure. If air alone set the length it would be −1.

| | Announced | Abrupt | Difference |
| --- | ---: | ---: | ---: |
| **Planned, all phases** (97.5%) | **−.31 (−.60 to −.19)** | −.18 (−.30 to −.09) | **−.13 (−.35 to −.02)** |
| Second program, medians by tag | −.93 | −.62 | −.20 (−.44 to −.02) |
| Afterwards: series after a pause, bottom of the dive (95%) | −.51 (−.77 to −.39) | −.67 (−.99 to −.40) | +.16 (−.03 to +.32) |
| Afterwards: hardly rising or sinking (95%) | −.37 | −.58 | +.20 (+.08 to +.30) |

**The frozen rules held, and the reading does not.** Once the phase of the dive is taken out the difference is gone or turns round. Abrupt pauses are common on the way down, where series are short for other reasons, and that flattened their slope. We should have planned for that, since the fourth plan was made for the same trap.

**What stands: air seems to limit all series.** At the bottom both kinds get shorter with depth, much as Wahlberg reported in 2002 for a few whales. In series that began after a pause, whales make about 145 clicks before an announced pause at 300 to 500 m, 127 at 500 to 700 m, 97 at 700 to 900 m and 78 below 900 m. Before abrupt pauses it is 125, 117, 85 and 67. So the late click does not single out the pauses for air. What sets the two kinds apart is open again.

## What it may mean

- The stop seems to be under way one or two clicks before it is there. The clicks may slow because pressure in the head is falling. The movement of the body speaks a little for that and against a change of mind, at least for announced pauses.
- **For this project:** a hunting whale's next pause is a fair test bed for forecasts. It has 31,321 outcomes, and beating .713 is a clear task.
- A pause says nothing about calls or their meaning, and nobody has shown that whales listen for a late click. @abarsegov asked whether the late click of one tagged whale warns of the next pause of its *companion*, on paired tags of the same list. It did not: the gain was positive in 3 of 8 groups ([test](https://github.com/abarsegov/whales2human/blob/1bf35fc932099b68f6dd89e7f495bce0b42f2b47/experiments/late-companion.md)).

## What to test next

1. The same prediction on more new sperm whales: a ratio of 2 or more in three quarters of the tags with 10 pauses. One of one so far.
2. Two kinds of pause on new whales, by the fourth plan. The idea that only the announced ones are for air was tested and is not shown.
3. More dolphins, or porpoises, with 100 pauses in each tag. Prediction: above 1 and below the 4.9 of sperm whales.

## Limits

- The same series gave the idea in T-1762. In the first part only the direction in time and the held-out places are new.
- Three of the 27 tags of S06 have one compass axis with the wrong sign. That can distort turning. The second program does not use the compass.
- For dolphins and beaked whales we had to choose what counts as a pause: six usual gaps. For sperm whales it stayed at 3 s.
- Clicks were found by people and programs of others. If faint clicks at the end of a series are missed more often, some pauses start later than listed.
- Tags of one place and year are often one group of whales. The intervals of the forecast allow for that, those of the table draw single tags.
- For 32 tags the list gives no place. They are held out by the year of the tag name.

## Credit

Click times: Marques and colleagues and the teams behind the tags, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Movement: Jacobs and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture). New records: Tønnesen, Oliveira, Johnson and Madsen, Arranz and colleagues, Visser and colleagues, all [CC0](../../SOURCES.md#s1767c-click-times-outside-s429c). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
