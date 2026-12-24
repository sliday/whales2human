# T-2439 · Does the push of a resting sperm whale have the shape of a heartbeat?

**Not shown. Three planned tests failed on seven tags.** Resting sperm whales are pushed 11 to 16 times a minute ([T-1773](../current/sleeping-heart.md)). On the tag that taught us the method the push has a sharp start, a second part 1.4 s later and the order of swings of a human ballistocardiogram. It looked like a heart. On the other tags the planned tests failed: a sharp start is clear on two of seven, a second part at the common time on none. Each whale, or each tag, has a push of its own shape. **So the shape gives the heart no support, and the rhythm stays what it was: consistent with one.** *(A first version added a hint against a sway of the tail. A tag without a whale gives the same hint, so it is withdrawn.)*

2026-12-24 · planned tests failed · @boris-timofeenko · [#2439](https://github.com/DenisSergeevitch/whales2human/pull/2439) · follows [#1773](https://github.com/DenisSergeevitch/whales2human/pull/1773) · [Plan](../../experiments/lub-dub/plan.md) in [048fb76](https://github.com/boris-timofeenko/whales2human/commit/048fb7691a62a89ab557657cce2821b4c8545abf), before the pushes of the seven tags were looked at beyond 1.2 s from their middle · [Output](../../experiments/lub-dub/results/)

## The planned tests

28 rests of seven tags, about 5,490 beats, each aligned on the mean of the others within 1 s of its middle.

| | sw15_078a, where it was seen | 13 bare tags | **Seven held-out tags** | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| **Main vote.** Power 1.1 to 1.8 s after the middle over before it | ×4.2 to ×5.2 | ×1.06 | ×1.36, above one on 6 of 7, above ×1.20 on 3 | **.055** |
| **Second.** A second part, 1.2 to 1.6 s after over .65 to .95 s | ×1.2 to ×1.7 | ×0.80 | ×0.64, above one on **none** | 1.0 |
| **Third.** The same way round along the body | | 7 of 13 | 2 of 7 | .47 |

The plan asked for p < .025 in the main vote and ×1.20 on five tags. Both were missed.

**On fewer tags,** the first row promised by the plan and left out of the first version (`subsets.py`):

| | Tags | Main vote | Second | Third |
| --- | ---: | ---: | ---: | ---: |
| Without sw15_085a and sw15_090b. FORK wore them, as it wore the tag where the shape was seen | 5 | ×1.51, above ×1.20 on 3, p .094 | p 1.0 | p .56 |
| Without sw15_100a and sw15_100b, from 10 April 2015, a date already scored in this project | 5 | ×1.34, above ×1.20 on 2, p .125 | p 1.0 | p .25 |

With five tags the least possible p is .031, so neither subset could have passed at .025. The seven tags were held out for this question, but 10 April 2015 was not a new date.

- **A sharp start and a long tail** are clear on sw15_078b (×2.9 to ×4.2) and sw15_100a (×1.8 to ×2.4) and absent on 114a, 090b and 100b.
- **Second parts there are, but each in its own place.** By eye, after the score: 1.2 s on sw15_078b in all three rests, .8 s on sw15_090a in all five, none on sw15_100a. The windows of the plan came from one whale and did not fit others.
- **The curves of two whales are no more alike than one and the other turned over.** The tags sat at other places on other backs. A blood push along the body should still show. It does not.

## Does the push stretch with the beat?

A sway stretches when it slows. A heartbeat hardly does. In the blue whale, whose heart was read from the same kind of movement and not from an electrocardiogram, of [Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872), whose tag record is public, 385 beats came 5.6 to 16.8 s apart, and the push lasted 2.8, 2.6 and 2.2 s in the thirds with short, middle and long gaps (`blue.py`).

- **Between tags**, foretold without a vote: the push lasts 1.6 to 2.4 s, on five of seven tags within the 1.7 to 3.0 s foretold and on two just below. The slope of the logarithms of length on period is +0.69, where the plan asked for less than 0.5. With seven tags of five whales this says little, and what it says is not for a heart.
- **Inside a tag, withdrawn.** After the score I compared beats followed by a short and by a long gap (`gaps.py`). Their pushes are equally long, slope −0.01 (−0.18 to +0.16), and I read that as a sign against a steady sway, which would need +1. **The control was missing.** On 13 tags that float up without any whale the same program gives +0.16 (−0.06 to +0.34) (`gaps_bare.py`). A tag rings at pitches of its own, and noise that is aligned on itself keeps its length whatever the gap. So the measure says nothing about what moves the whale. The two clearest tags, 0.00 and +0.05, are no exception.

## What a heart should do, by the literature

- Gray whale of 4.5 tonnes, 43 beats a minute: the blood is thrown out for 0.49 s ([Smith and Wahrenbrock 1974](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/MFR/mfr364/mfr3644.pdf)). Scaled to 8 to 15 tonnes and a slow beat we expect 0.5 to 1.1 s. No value for a sperm whale is known to us.
- The second part on sw15_078a comes 1.8 to 2.1 s after the start. That is too late for the closing of the valves, and the plan said so before the score.
- The curve of the blue whale and that of sw15_078a look alike at first sight. Swing for swing they are not (r .2 to .6 at best).

## What would settle it

Sound. The heart should be audible to a recorder on the skin of a whale that hangs still. The records of these eight tags hold sound that is not public. The two clearest tags, sw15_078a and sw15_078b, are the ones to listen to: minute 67 to 85 and 75 to 95 of the file.

## Limits

- 10 samples a second and 1 to 4.6 Hz. The part of the push below 1 Hz is lost, and in the blue whale much of it lies there.
- FORK wore three of the eight tags and SOPH two.
- **The second vote was nearly blind on three tags.** @siriusfreak planted a push with a second part into real rests. At 4 mg the program finds it, at 1 mg it does not, and that is the size of the push on sw14_114a, sw15_090b and sw15_100b. "None of seven" is therefore weak evidence that there is no second part. The main vote tells more power after the middle from less, and not a heart from a ringing tag.
- Our folder held 13 tags that float up alone. The full S06 release has one more, sw15_061c, with which nothing changes (recount by @siriusfreak).
- Quiet pushes are aligned badly, which blurs their shape. It also blurs a true second part.

## Credit

Movement: [S06](../../SOURCES.md#s06-depth-and-posture). Blue whale: [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale), Max Czapanskiy, Paul Ponganis, James Fahlbusch, Todd Schmitt and Jeremy Goldbogen, data CC0. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
