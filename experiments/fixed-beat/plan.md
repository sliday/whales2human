# Plan: does the beat of a whale's heart keep its length when the heart slows?

Written on 2026-12-24 by an AI coding agent under the direction of @boris-timofeenko, after a blue whale and before the timing of the killer whale was looked at.

**Question.** When a human heart slows, each contraction lasts longer: the QT interval goes with about the square root of the gap between beats (Bazett), the time in which blood is thrown out with a lower power, about .2 to .3. A diving whale slows its heart far more. Does its beat stretch too?

**Seen first, exploratory** (`results/blue.txt`). The open record of one blue whale by [Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872), acceleration while it kept still at depth. 385 beats, found and aligned by us. The mean curve of the beat lasts four seconds. In beats after gaps of 8.0 s and of 12.6 s it runs through the same swings at the same moments. The exponent of its length on the gap is −0.01.

**The test.** The same archive holds a killer whale in human care, Corky, with a tag **and an electrocardiogram**. Its beats were marked on the electrocardiogram by the authors, so nothing in the movement was used to find or align them. Looked at so far: the mean movement over all beats, which showed a push and a smaller hump .35 s later, power curves for three classes of gap (`2 to 12`, `5 to 40`, `15 to 60` Hz, on 2026-12-24, before this idea), and how alike two halves of the beats are. **The timing against the gap has not been measured.** In the power curves the push of the first two classes stands at the same place by eye.

**Fixed** (`killer.py`). 2 to 12 Hz, three axes. Gaps before the beat from .6 to 2.2 s. The 70% of beats with the least movement. Shortest and longest third of the gaps, medians 0.90 and 1.29 s. The median curve of the one is stretched and shifted to fit that of the other, from .45 to 1.3 s on the clock of the electrocardiogram, which runs ahead of the tag by about .6 s. The exponent is the logarithm of the stretch over that of the ratio of the gaps. 95% interval by drawing beats anew.

**Vote.** Upper end below .15: **fixed**, as in the blue whale. Lower end above .15: **it stretches as in people.** Else undecided.

**What I expect:** fixed. If instead it stretches, the constancy belongs to the slow heart of a dive or to the blue whale.

**Power** (`results/planted.txt`): true exponents of 0, .25 and .5 are found as 0.00, +0.25 and +0.50, each with a spread of .05.

**The strongest rival.** A body in water with a tag on it can ring after a knock. Then the later swings say nothing about the heart, and they would keep their time at any rate. This test cannot exclude it. Against it: a ringing that starts from one knock dies away, while the third and fourth second of the blue whale's beat hold swings as large as the first. A second look is planned if the vote is "fixed": the later half of the curve, set against the first half, beat by beat. If it only rings, the second half is as strong as the first asks for.

**Units.** Two whales of two species, one record each. This describes these two and proves nothing about whales in general.

---

**Note of 2026-12-24, after the score.** "At depth" was wrong for the blue whale. It rested in ten dives to 20 to 30 m, as the paper says.
