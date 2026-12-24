# Plan · Can the heart of a sleeping sperm whale be seen in its tag?

Frozen after one whale was looked at and before any other was. Owner @boris-timofeenko.

**Why.** A paper of 2026 on the slow clicks of males says that the heart rate of diving sperm whales is unknown, guesses about 6 beats a minute from smaller animals, and asks for it to be measured ([Videsen and colleagues](https://doi.org/10.1111/nyas.70289)). Each beat pushes the body a little. In blue whales this push was read from the accelerometer of a tag while the whale kept still ([Czapanskiy and colleagues 2022](https://doi.org/10.1242/jeb.243872)). Sperm whales hang motionless for 10 to 25 minutes at a time ([T-1621](https://github.com/DenisSergeevitch/whales2human/pull/1621)). Nobody seems to have looked there. A search on 23 December 2026 found popular pages with figures and no measurement behind them.

**What I looked at to build the method:** tag sw15_078a alone, three rests. The acceleration between 1 and 4.6 Hz comes in bursts of about 1 mg every 5.3 s, 11 a minute. The burst has the same shape in all three rests. The rate climbs from about 10 to 11.5 through a rest.

**Held out:** 28 rests of 500 s or more on seven tags of [S06](../../SOURCES.md#s06-depth-and-posture): 078b, 085a, 090a, 090b, 100a, 100b, 114a. Their rests were found by T-1621, their pitch, depth and stirs were seen there. Nobody looked for a rhythm. By the names of the wearers 090b is the whale of 078a. So these are six new whales at most, and one known one twelve days later.

## Measure

First and last 60 s of a rest are cut off. Band 1 to 4.6 Hz, logarithm of the length of the three-axis vector, smoothed at 0.8 Hz. **Rate:** the first peak of its autocorrelation between 2.5 and 15 s that reaches 70% of the highest one there, 4 to 24 a minute. On 078a the rule of the highest peak had once picked the double period. That was changed before any other tag was opened. So was the test of shape, which had been too loose.

## Tests

1. **There is a beat.** In a rest: the peak is higher than in 99% of 500 copies whose envelope is cut into pieces of 2 to 4 s and shuffled. Asked: 80% of the 28 rests.
2. **It belongs to the whale.** Rates of one tag differ less between its rests than rates of different tags. Tags dealt out anew, p < .05.
3. **The push has a fixed shape.** Bursts of a rest are aligned over three axes. Each is correlated with the mean of all the others, and the median taken. Chance: the same steps on 100 copies with the same spectra on and between the axes and random phases. Asked: above the best of 100 in 80% of the 28 rests. Waves or a slow tail would not repeat a shape within a tenth of a second. Whether two rests of one tag share the shape is reported.
4. **It is not the sea.** Waves off Dominica have like periods and would push two whales side by side alike. (a) Coherence of the envelope with pressure at the beat below .2 in 80% of rests. (b) 090a and 090b, and 100a and 100b, slept at the same time. Within a common rest the two envelopes must not run together: correlation at the best lag within 3 s not above 95% of the values at lags of 60 to 300 s, in seven of nine common rests.
5. **It behaves like a heart.** The rate of the last third of a rest is higher than that of the first, as it was in 078a and as in blue whales. One-sided p < .05 over rests by sign flips, tags kept whole.

**A heartbeat** is claimed if 1, 3 and 4 hold and 2 or 5 as well. If 1 fails, there is nothing. If 1 holds and 3 or 4 fails, it is an unexplained rhythm.

## Rivals that would remain

The electronics of the tag could make a pulse. It would be the same in all tags of one kind, would not change through a rest, and would also be there when the whale is awake. Slow fanning of the tail could make bursts, but a beat of the same shape within a tenth of a second over 15 minutes is not known of it. Nothing here replaces an electrode.

**Check:** a second program without shared code takes the difference of samples, a harmonic sum of its spectrum and no autocorrelation. Its rate must agree within one beat a minute in 80% of rests.
