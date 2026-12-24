# Plan: does the push of a resting sperm whale have the shape of a heartbeat?

Written on 2026-12-24 by an AI coding agent under the direction of @boris-timofeenko, before the mean push of any tag but sw15_078a was looked at beyond one second from its middle.

**Question.** Resting sperm whales are pushed 11 to 16 times a minute ([T-1773](../../theories/current/sleeping-heart.md)). It is consistent with a heart, and a faint, regular beat of the tail is the main rival. A heart gives a push that starts sharply and has a length of its own, set by the size of the animal and little by the rate. It lies the same way round in every animal.

**What was seen first, on sw15_078a alone** (`results/developed.txt`). Beats aligned on their middle second, 1 to 4.6 Hz, 470 beats of three rests. The push begins sharply .6 s before its highest point, falls to a trough at .8 s, rises again at 1.2 to 1.5 s and is over at 2 s, in a beat of 5.4 s. Along the body the first three swings are to the tail, to the head and to the tail, in all three rests. That is the order I, J, K of the human ballistocardiogram.

**What a proven heart does** (`blue.py`, looked at before this plan). [Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872) read the heart of a blue whale from its tag and gave the record away. I aligned 385 of its beats in the same way. The push starts sharply, swings and is over long before the next beat. Its beats came 5.6 to 16.8 s apart. In the thirds with short, middle and long gaps the push lasted 2.8, 2.6 and 2.2 s, so it did not grow with the gap. In detail, swing for swing, its curve is **not** like that of sw15_078a (r .2 to .6 at best), so no test is made of that.

**What was known of the other tags.** They are the seven held-out tags of T-1773, 28 rests. Their beat, rate and the likeness of pushes within 1.2 s of the middle have been scored. The second part, the lengths and the direction along the body have not.

**Method, fixed** (`score.py`). Each beat is aligned on the mean of the others within 1 s of its middle, over three axes. Time 0 is the highest point of the median power, smoothed over .3 s. The windows below lie outside the second used to align, so aligning cannot make them.

**Main vote, a push and not a sway.** Median power 1.1 to 1.8 s after the middle over that 1.1 to 1.8 s before it, as a logarithm, mean over the rests of a tag. A rhythmic sway is alike before and after. On sw15_078a it is ×4.2 to ×5.2, on 13 bare tags ×0.96 to ×1.20. Above zero over the seven tags, exact sign flips, one-sided p < .025, **and** above ×1.20 on at least 5 of 7.

**Second vote, two parts.** Median power 1.2 to 1.6 s after the middle over that .65 to .95 s after it. Windows from sw15_078a, not moved. One-sided p < .0125. A push that rings and dies away gives a value below zero.

**Third vote, the same way round.** The mean push along the body (the first axis of `Aw`), against that of sw15_078a: best likeness with shifts up to .3 s, less the best likeness to the same curve turned over. One-sided p < .0125. A heart lies the same way in every whale. A tag that rings has no reason to.

**Foretold, no vote:** the push lasts 1.7 to 3.0 s on each tag, and its length does not keep to a fixed share of the beat. The slope of the logarithms of length on period is below 0.5. It would be 1 for a sway or any wave with overtones. The periods differ only from 3.7 to 5.6 s, so this is weak.

**Bare tags, looked at before this plan** (`results/bare.txt`). On 13 tags that float up alone after over before is ×1.06 in the mean, the second part over the trough ×0.80 and above one on none, and the way round is right on 7 of 13. So the method makes none of the three.

**What would count against a heart:** the main vote fails, or the length of the push grows with the period in proportion.

**The second part comes later than the end of a contraction should.** In the ballistocardiogram of a gray whale of 4.5 tonnes at 43 beats a minute the blood was thrown out for 0.49 s ([Smith and Wahrenbrock 1974](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/MFR/mfr364/mfr3644.pdf)). Scaled to 8 to 15 tonnes and a slow beat that gives 0.5 to 1.1 s (our estimate, no value for a sperm whale is known). On sw15_078a the bump stands 1.2 to 1.5 s after the highest point and 1.8 to 2.1 s after the start. So it is **not** read as the closing of the valves. It may be the filling of the heart or a slow swing of the body. The second vote asks only whether it is there in other whales.

**What this cannot show.** A single stroke of the tail with its recoil can have two parts as well. Then its times would depend on the way the animal swims. There is no electrocardiogram, and 10 samples a second are few.

**Overlap.** sw15_085a and sw15_090b were worn by FORK, the whale of sw15_078a. The votes are also given without them. sw14_114a and sw15_100b were both SOPH.
