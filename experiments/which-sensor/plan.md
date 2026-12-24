# Plan · Which sensor of three tags has the wrong sign? The side of rolling over as a clue

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Pushed before the program opened one of the three tags.

**Why.** One axis of one sensor has the wrong sign in sw14_106b, sw14_114b and sw14_119b ([#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613)). The Earth's field cannot tell the accelerometer from the magnetometer. The two repairs are mirror images of each other. The placement of the tags gave no answer (two against one). Companions point to the accelerometer ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)), but that clue is a shared course, and T-1614 tests just that. Five verdicts hang on the answer.

**The clue.** Only something that is not the same left and right can tell mirror images apart. Hunting sperm whales go over their left side in 62% of rolls ([T-1838](https://github.com/DenisSergeevitch/whales2human/pull/1838)). If the accelerometer is wrong, the published roll of the three is mirrored and they should seem to prefer the right. If the magnetometer is wrong, their roll is as good as any.

**What I know already.** T-1838 lists the shares of rolls by the left side for each tag: 49, 40 and 46% for the three, its three lowest. So clue 1 will point to the accelerometer, and only its strength is open. **Clue 2 has the vote.** Its numbers for the three tags are in no file of the project that I found, and I have not computed them. It is no independent event: a whale that goes over the left side often goes on round.

**Clues.** Below 100 m, within 60 degrees of level, faults bridged and records ended where the tag came off ([#2428](https://github.com/DenisSergeevitch/whales2human/pull/2428)), no compass repair.

1. Side of each roll from upright (within 45 degrees) to upside down (over 135), the rule of T-1838 in new code.
2. Direction of each full turn about the long axis, 300 degrees or more without 45 degrees back. It needs no zero of the roll, so a crooked tag cannot make it.

**Score.** The share by the positive side of a tag, compared with the sound tags (sw16_133b left out, at least 10 events): Student's t for one new tag, with the mean and spread of the sound tags and one degree of freedom less than whales. The ratio of its value for the mirrored share to that for the published share says how much better the accelerometer fits. For the three together the ratios are multiplied. That takes one cause for all three, which their common axis, month and kind of error suggest but do not prove.

**Decision.**

- **Accelerometer:** clue 2 gives at least 20 to 1 for the three together, and clue 1 more than 1 to 1. **Magnetometer:** the reverse. Otherwise **undecided**.
- A single tag is settled only by 20 to 1 for that tag in clue 2. The three may have different faults, so this is reported for each.

**How good is the rule?** Tried on the sound tags before this plan ([sound.txt](results/sound.txt)): 19 tags of 14 whales. All are right as published. Judged by the other whales, any three tags of three whales come out right in 869 of 869 cases in both clues, none wrong and none undecided. One tag alone comes out right in 79% (clue 1) and 84% (clue 2), never wrong, else undecided.

**Attempts to break it.** The zero of the roll moved by 15 and 30 degrees each way (clue 1). Full turns of 200 and 400 degrees. Only the three sound tags of April 2014 as the measure. First and second half of each record. A plain count in place of Student's t: how many threes of sound tags have a mean as low as the three. A second program from the raw axes.

**Limits known now.** 14 whales of one island and three springs. The side belongs to these whales, no other sea has been tested. If the three whales prefer the right by nature, the answer is wrong. No date is new.
