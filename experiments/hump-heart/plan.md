# Plan: the beat of resting humpback whales

Written on 2026-12-24 before any rate or beat was computed on a humpback.

**Question.** Resting sperm whales give a small regular push, 11 to 16 a minute, that we took for the heart ([T-1773](../../theories/current/sleeping-heart.md)). The method reads the known heart of a blue whale (#2476). If it reads hearts, it should find one in a third kind of whale, at the rate that electrocardiograms give for that kind.

**What rate.** Heartbeats of four other humpbacks from electrocardiograms ([Stanford Digital Repository gc221hc9325](https://purl.stanford.edu/gc221hc9325)): in the calmest quarter of their dives the median rate is 10.8, 12.7, 13.8 and 19.8 a minute. We ask for **10 to 16**.

**Data.** 21 humpbacks off the Antarctic Peninsula, 5 samples a second (raw data of the BEBE archive, Zenodo 7947104). Still stretches: 120 s or more, deeper than 3 m, by pieces of 20 s no stroke above .02 g, no change of depth above .15 m/s, no turn above 10 degrees. 56 stretches on 11 whales. Seen so far: their number, length and the size of the noise between 1 and 2.3 Hz.

**Method.** That of T-1773 with one change. The band is 1 to 2.3 Hz in place of 1 to 4.6, since the files hold no more. **Does it still work?** The record of the blue whale, thinned to 5 samples a second and in this band, gives the right rate within 10% in 33 of 41 stretches, as many as before.

**Without a whale.** 129 pieces of 160 s from tags that floated free, thinned to 5 samples: a rate of 10 to 16 in 28%, a beat at p < .01 in 2%.

**Votes, both needed.**
1. The share of stretches with a rate of 10 to 16 is above 28%, and so is the lower end of its 95% range over whales.
2. The share with a beat at p < .01 is above 2%, and so is the lower end.

**Rival: the swell.** Waves of 4 to 6 s give 10 to 15 a minute as well. A stretch in which the bursts go with the depth at the rate of the beat (coherence .5 or more) counts as a miss in both votes.

**Power is low** (`results/planted.txt`). The humpbacks are quiet, .9 mg, but a push of 1 mg gives the right rate in 27% of pieces only, 1.5 mg in 61%, 2 mg in 85%. The push of the blue whale has peaks of 2.5 mg in this band. So if the votes fail, a heart weaker than 1.5 mg remains possible, and nothing is shown against T-1773.

---

**Note of 2026-12-24, after the score.** Both votes passed. The first version of the second program had a fault (it halves rates above 10 a minute) and was replaced after its result was seen. Both outputs are kept. The replacement was chosen on sperm whales.
