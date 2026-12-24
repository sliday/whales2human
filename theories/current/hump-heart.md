# T-2498 · The same beat in resting humpback whales

**The method that found a beat in resting sperm whales finds one in resting humpbacks, and a second program finds it too.** 16 of 56 still stretches hold a beat (29%, tags without a whale 2%). **Whether it runs at the rate of a heart is less sure.** The planned vote on the rate passed: 57% of the stretches lie between 10 and 16 a minute, against 28% without a whale. But it leans on one whale and was not confirmed by the second program. The 10 to 16 came from electrocardiograms of four other humpbacks, one of which, at 20, lies outside. None of the whales here wore an electrode, so nothing shows that this beat is the heart.

2026-12-24 · planned prediction held, with one doubt from the second program · 11 whales · @boris-timofeenko · [#2498](https://github.com/DenisSergeevitch/whales2human/pull/2498) · follows [T-1773](sleeping-heart.md) and [#2476](https://github.com/DenisSergeevitch/whales2human/pull/2476) · [Plan](../../experiments/hump-heart/plan.md) in [a09be90](https://github.com/boris-timofeenko/whales2human/commit/a09be90751796fd431449ea09466490cd53b3811), before any rate was computed on a humpback · [Output](../../experiments/hump-heart/results/)

## Result

21 humpbacks off the Antarctic Peninsula, 5 samples a second. 56 stretches of two minutes or more, on 11 whales, in which the whale lay still below 3 m.

| Vote | Humpbacks | 95% over whales | Tags without a whale |
| --- | ---: | ---: | ---: |
| 1. Rate between 10 and 16 a minute, as electrocardiograms ask | **57%** | 30 to 78 | 28% |
| 2. A beat at p < .01 | **29%** | 10 to 44 | 2% |

Both votes pass. The same records, cut into pieces of 2 to 4 s and dealt anew, give a fitting rate in 24%. The method is that of T-1773 with the band cut to 1 to 2.3 Hz, because the files hold no more. In this form it still reads the known heart of a blue whale, right within 10% in 33 of 41 stretches.

## Attempts to break it

- **Swell?** Waves of 5 to 6 s have the same rate. Water does not move with them at 40 to 50 m, where the whale with the clearest beat lay. Bursts that go with the depth were counted as misses.
- **A weak stroke of the tail?** Humpbacks can stroke at such rates. The bursts go with the slow movement of the body in 3 of 14 stretches with a beat, and in 15 of 42 without. Leaving out all of these gives 58% and 29%. In the stiller half of the stretches the rate fits in 68%, in the less still half in 46%.
- **One whale?** `mn10_151a` has 19 of the 56 stretches and most of the beats. Without it 17 of 37 have a fitting rate, 46%, and the range over whales is **24 to 77%, which reaches below the 28% of tags without a whale**. A beat is left in 6 of 37 (16%, 7% at the lower end, by @siriusfreak).
- **Second program,** no shared code, another rule for stillness and the spectrum in place of the autocorrelation. It **confirms the beat:** p < .01 in 13 of 36 stretches (36%, chance 1%), on 6 whales. It **does not confirm the share of rates from 10 to 16:** 39% against 29% by chance, 95% of the difference -16 to 28 points. Its beats run at 6 to 14, most at 9 to 11.6, on both sides of our lower limit. So the beat is firmer than the exact rate.
- **A fault on the way.** The first version of that program gave 17% and rates of 4 to 11. It takes half the rate where the true one is above 10. We saw that on sperm whales, changed the rule there and applied it to the humpbacks once. Both outputs are kept.

## Three kinds of whale

| | Rate at rest under water | How known |
| --- | --- | --- |
| Blue whale, about 70 t | 4 to 9 a minute | push, by its finders ([Czapanskiy and colleagues 2022](https://doi.org/10.1242/jeb.243872)) |
| Humpback, about 25 t | 9 to 14 | push, here. Electrocardiogram: 10.8, 12.7, 13.8 and 19.8 in the calmest dives of four whales |
| Sperm whale, about 10 t | 11 to 16 | push, [T-1773](sleeping-heart.md) |

The smaller the whale, the faster the beat, as hearts do. Three kinds are no law, and the masses are rough.

## What was known

[Blawas and colleagues (2026)](https://doi.org/10.1073/pnas.2613082123) put electrodes on humpbacks. A whale of 24 t resting at the surface had 18.5 a minute on average and 15.4 ± 3.4 between breaths. The push of the heart has been read by accelerometer in a killer whale and a blue whale (Czapanskiy and colleagues). We found nobody who had read it in a humpback, in a search of one evening.

## Limits

- No electrode and no accelerometer on the same humpback. The rate fits, the source is inferred.
- The tests are weak: a push of 1 mg gives the right rate in 27% of made-up pieces, 1.5 mg in 61%. In 40 of 56 stretches no beat is seen.
- The range of 10 to 16 came from four whales of another ocean or season, and we chose it by their calm dives.
- The heart of the blue whale speeds up through each breath hold and the beat of the sperm whales does not (#2476). The stretches here are too short to ask that.

**Next decisive test.** The tags of Blawas and colleagues hold both, electrodes and an accelerometer. Frozen: in still stretches the push gives the rate of the electrodes within 10% in at least half. If it does so in less than a quarter, the push is not the heart, here and probably in the sperm whales.

## Credit

Tags: **Ari Friedlaender** and field team, in the BEBE archive of Benjamin Hoffman and colleagues, [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula). Heartbeats by electrode: **Ashley Blawas** and colleagues, [S2498E](../../SOURCES.md#s2498e-heartbeats-of-rorquals). Known heart of a blue whale: Max Czapanskiy and colleagues, [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale). Tags without a whale: [S06](../../SOURCES.md#s06-depth-and-posture). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
