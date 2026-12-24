# Fifth plan · Does the beat quicken after a jolt?

Frozen before any rate next to a jolt was measured. Owner @boris-timofeenko.

Resting whales sometimes jolt. When a sleeping mammal stirs, its heart speeds up for some seconds. A faint fanning of the tail, the main rival left, has no reason to do so. So the beat should be faster just after a jolt than just before it.

**Seen so far:** the number of jolts in each rest and how many stand alone. By that count about 16 are usable on the six tags that every method accepts (078a, 114a, 078b, 085a, 090a, 100a). That is few.

- **Jolt:** a second in which the push (1 to 4.6 Hz) exceeds 6 times the median of the strongest push of each second of the rest. Seconds within 10 s are one jolt. It stands alone if no other lies within 45 s, and at least 50 s of rest lie on both sides.
- **Rate** before: from 42 to 4 s before the jolt. After: from 4 to 42 s after it. First high peak of the autocorrelation as in `score.py`, only within 35% of the rate of the whole rest. If a window has no peak above .1 the jolt is dropped.
- **Score:** mean of ln(after / before) over jolts. Chance: the same at random moments of the same rests that have no jolt within 45 s, one for each jolt, 5,000 draws.
- **Quickens:** one-sided p < .05. **Does not quicken as a heart would:** the upper end of the 95% interval lies below +5%. Otherwise undecided.

Without a vote: the first 20 s after the jolt alone, and the two weak tags.

**Sensitivity:** random moments with the time after them compressed by 5, 10 and 20%, share of draws found.

**Noted before the score.** 17 jolts stand alone on the six tags. A quickening of 5% is found in 53% of draws, of 10% in 93%, of 20% in all, with nothing planted in 3%.

**Check:** a second program without shared code finds single beats as peaks of the sum of absolute second differences and compares the median interval of up to six beats after a jolt with six before.
