# T-2476 · Would the method of T-1773 find a heart that is known to be one?

**Yes, in a blue whale.** The method that found a beat of 11 to 16 a minute in resting sperm whales ([T-1773](sleeping-heart.md)) was run without any change on an open record in which others had read the heart. At the same 10 samples a second it gave the right rate, within 10%, in **33 of 41 stretches (80%)**. The plan asked for 70%, and luck gives 26%. From stretch to stretch its rate follows the true one with a rank correlation of +.90. **This shows that the method can read a whale's heart. It does not show that the beat of the sperm whales is one,** and one comparison speaks against it: the heart of the blue whale speeds up through every breath hold, by ×1.64, and the beat of the sperm whales does not.

2026-12-24 · planned test held · @boris-timofeenko · [#2476](https://github.com/DenisSergeevitch/whales2human/pull/2476) · control for [T-1773](sleeping-heart.md) · [Plan](../../experiments/heart-control/plan.md) in [aa9254b](https://github.com/boris-timofeenko/whales2human/commit/aa9254b711c656a0f066e880f0697d4be90bcc21), before the method was run on this record · [Output](../../experiments/heart-control/results/)

## Why ask

T-1773 has been tried on tags without a whale, where it should find nothing. It had never been tried where it should find something. So a reader could not tell whether ten samples a second are enough, or whether the program finds a beat of its own in any still whale.

[Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872) checked on a killer whale with an electrocardiogram that the heart can be read from the acceleration of the body. Then they read it in a blue whale at 400 samples a second, while it rested in ten dives to 20 to 30 m. They thought that 10 to 15 samples a second might be enough, and advised 50. The record is public, thinned to 10 samples a second as well.

## Result

| 41 stretches of 60 to 214 s without movement | |
| --- | ---: |
| **Rate within 10% of the true one, the vote** | **33 of 41, 80%** |
| The same with the true rates dealt anew among the stretches | 26%, never above 54% in 20,000 deals |
| Rank correlation of the two rates | +.90 |
| Above 500 shuffled copies at p < .01, the rule of T-1773 | 31 of 41, 25 of these within 10% |

The true rates run from 3.7 to 9.3 beats a minute, with some 4 to 24 beats in a stretch. A rest of a sperm whale holds 90 to 350. One stretch of 42 has no true rate, since too few beats were found in it.

**The eight misses** are off by 9 to 33%, four too fast and four too slow. None of the 41 is a double or a half of the true rate. *The rule of T-1773 passed six of the eight.* So a beat that stands above its shuffled copies can still have a rate that is wrong by up to a third in so short a stretch.

## After the vote (`attack.py`)

- **The pushes are of one size.** Between 1 and 4.6 Hz the usual movement of the still blue whale is 0.69 thousandths of g, and its strongest 5% reach 2.96. In the resting sperm whales of T-1773 it is 0.47 to 0.75 and 1.1 to 2.3. The two tags on which T-1773 is weak, 090b and 100b, are among the three quietest.
- **Noise.** With the record of bare tags added at half a thousandth of g the method still finds 76%, at one thousandth 63%, at two 30%. A bare tag has 1.54. This is why the band of T-1773 is blind on tags that float up ([the page says so](sleeping-heart.md)).
- **The noise by itself** gives the true rate in 10%.
- **The threshold of the true rate** (`threshold.py`, after a remark of @DenisSergeevitch). The true beats are peaks of a smoothed curve that stand out by at least .35 of its range, the 5th to the 98th percentile of the stretch. The authors part large peaks from small ones in another way, by clustering their heights. The fixed number is ours, and an earlier version of this page did not mention it. The vote passes for every threshold tried from .25 to .45 (71 to 81%) and fails at .20 (29 of 42, 69%) and at .50 (20 of 35, 57%). At these two ends the count of true beats moves to 466 and 297, against 394 in the vote, so there the reference itself seems to add or miss beats. A true rate without any threshold, from the autocorrelation of the same curve, gives 31 of 42 (74%).

## A point against the heart of the sperm whale

Looked at after the vote (`course.py`). The blue whale rests in dives of some ten minutes. From the first still stretch of a dive to the last its heart goes from 4 to 5 beats a minute to 5 to 9: ×1.64 (95% over dives 1.43 to 1.87), faster in **10 of 10** dives. The beat of T-1773 stays level through rests of 9 to 24 minutes: last quarter against first ×0.97 (0.93 to 1.02), faster in 14 of 31 rests, by more than ×1.43 in one. Ten of these rests (sw15_100a and sw15_100b) are from 10 April 2015, a date that had been scored in this project before. Without them it is ×0.98 (0.92 to 1.04), faster in 13 of 21. *(A first version left out three rests with a change beyond ×1.43 as misread. That would have hidden just the rise we were looking for. With all 31 the answer is the same.)* The rests begin after the way down, so the first minutes after the last breath are not compared. The plan of T-1773 had foretold a rise, and it failed there too.

So if this is a heart, it runs through a breath hold in another way than that of the only resting whale we can compare. The two are different animals: a sperm whale stores far more oxygen and is made for dives of an hour, in which 15 minutes may be no strain. That is a guess and saves nothing.

*One miss of the vote could not be avoided.* The method looks for gaps up to 15 s, and in the stretch at 85.2 min the true gap is about 16.3 s.

## What it does not show

- **Not that the beat of sperm whales is a heart.** Another regular movement would be read as well. Its shape gave no support either ([#2439](https://github.com/DenisSergeevitch/whales2human/pull/2439)).
- The true rates come from the same movement of the body at a finer grain, after the recipe of the authors, which we wrote anew. There is no electrocardiogram of this whale. The authors compared their recipe with one on a killer whale.
- **One whale, one tag, two hours.** The still stretches were chosen by the authors by eye.
- The plan guessed that luck would give 15%. It gives 26%, since the rates of the blue whale lie close together.

**Next decisive test.** The method on whales with an electrocardiogram and an accelerometer at once. Frozen: within 10% in 70% of still stretches of 60 s, in at least 3 of 4 whales. The records exist with the teams of Goldbogen and of Blawas and are not public.

## Credit

Record: **Max Czapanskiy, Paul Ponganis, James Fahlbusch, Todd Schmitt and Jeremy Goldbogen**, [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale), data CC0. Sperm whales: [S06](../../SOURCES.md#s06-depth-and-posture). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
