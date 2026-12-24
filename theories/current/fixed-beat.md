# T-2464 · The heartbeat of a resting blue whale keeps its length when the heart slows

**In one blue whale the push of each heartbeat keeps its length as a whole, whether the next beat is 8 or 13 seconds away.** When the heart had been beating 40% more slowly for two minutes, the four-second curve was longer by 0.4% (95% over dives 0.0 to 0.8). Rules that hold for people and for bears over the year would ask for 12 to 18%. We looked at this without a plan, in an open record. **Then we foretold the same for a killer whale with an electrocardiogram. That vote is undecided:** +0.24 on a scale where 0 is a fixed beat and people have .2 to .5, with a range so wide that it holds both (-0.01 to +1.11 with many draws). So a fixed beat is shown for one whale, resting under water in ten dives to 20 to 30 m, at 5 to 8 beats a minute. It is no rule for whales.

2026-12-24 · exploratory in one whale, planned test in a second undecided · @boris-timofeenko · [#2464](https://github.com/DenisSergeevitch/whales2human/pull/2464) · near [T-1773](sleeping-heart.md) · [Plan](../../experiments/fixed-beat/plan.md) in [f5007ff](https://github.com/boris-timofeenko/whales2human/commit/f5007ffd378e5c3d2829a3a8ab1f9b88d9780fb9), after the blue whale and before the timing of the killer whale · [Output](../../experiments/fixed-beat/results/)

## Why look

We search for the heart of resting sperm whales in their tags ([T-1773](sleeping-heart.md)) and asked what a proven whale heart looks like there. [Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872) read the heart of a blue whale from the acceleration of its tag and gave the record away. Blood thrown out of the heart pushes the body, and the tag feels it.

When a human heart slows, each contraction lasts longer. The whale slows its heart more than any person can. If its contraction grew in the same way, it would take a long time to empty the heart. If not, all the time gained goes into filling and rest.

## The blue whale

The whale rested, in ten dives to 20 to 30 m with breaths between. *(A first version called it deep diving. The paper says otherwise, and so does the depth in the file.)* 385 beats while it kept still, found and aligned by us, .3 to 6 Hz, three axes.

| Compared | Gap between beats | Stretch of the whole curve | Asked for by Fridericia's and Bazett's rules |
| --- | --- | ---: | ---: |
| Beats after a short and after a long gap | 8.0 and 12.6 s | 0.996 (0.992 to 1.005) | 1.16, 1.25 |
| **Beats after two minutes of a faster and of a slower heart** | **8.6 and 12.0 s** | **1.004 (1.000 to 1.008)** | **1.12, 1.18** |
| The first 1.5 s of the curve, after two minutes | 8.6 and 12.0 s | 1.008 | 1.12, 1.18 |

The ranges draw whole dives, ten in all (`dives.py`). A first version drew single beats, as if those of one dive were independent. They hardly change.

**The two halves of the curve are not quite alike.** The first half, up to 1.25 s after the middle, is stretched by 0.988 (0.988 to 0.996) after single long gaps, the second by **0.964 (0.952 to 0.976)**. So the later swings come a little earlier after a long gap, by 4%, the opposite of what people show. After two minutes of a slow heart the halves give 0.996 (0.988 to 1.004) and 0.988 (0.980 to 1.008). "Within 1%" holds for the curve as a whole and not for its second half. The first version of this page left that out.

The second row matters most, since a heart needs minutes to fit its beat to a new rate. A stretch planted by hand is read back to the second decimal. **Beat by beat,** without any mean curve, five marks of the curve come 1.4 to 3.5 s after its first trough. The exponents of their delay on the gap lie between −0.02 and +0.02. On the mean gap of two minutes four of five lie between −0.03 and +0.01, and one, at 3.1 s, is +0.07 (+0.05 to +0.10).

## The killer whale

Corky, in human care, wore a tag and an electrocardiogram. Its authors marked the beats on the electrocardiogram, so nothing in the movement was used to find them. We compared 132 beats after gaps of 0.90 s with 128 after 1.29 s.

**The vote: exponent +0.24 (+0.07 to +0.83), undecided.** We had expected a fixed beat, with an upper end below .15.

**The range of the vote was not sound,** as @DenisSergeevitch found. It rested on 100 draws, and its upper end stood at the edge of the search. With 2,000 draws and a search four times as wide (`killer_draws.py`) the exponent is +0.30 and the range **-0.01 to +1.11**. The verdict of the plan stays "undecided", now for a better reason: the range holds a fixed beat, the human rules and much more. Of twelve choices of band and share of beats eight have a range that includes zero there, and six in the first run (`killer_more.py`). A first version said that the vote leans to the human side. That is not supported.

 The heart of this whale beat at 47 to 67 a minute near the surface, some ten times faster than that of the blue whale under water. If the beat of this whale does stretch, two readings fit: the beat stretches at common rates and stops doing so in the slow heart of a whale that holds its breath, or the two species or animals differ.

## Could it be ringing?

**This is the strongest rival.** A body in water with a tag on it can swing on after one knock, and such swings keep their time at any rate. Then only the first second would speak of the heart.

- What rings after one knock has a fixed strength against the knock. Here it changes (`ringing.py`). After long gaps the middle of the curve is stronger against its first part by ×1.22 (1.13 to 1.32) than after short ones, and the last part is weaker against the middle by ×0.76 (0.69 to 0.83). Beat by beat the strengths of the parts hardly go together (rank r −.22 to +.13). So one knock and its ringing are not the whole story.
- The first 1.5 s, where the blood is thrown out, keep their time as well.
- We cannot tell which swing is which event in the heart. No valve can be heard in this record between 10 and 180 Hz.

## Resting sperm whales: the same look says nothing

The push of resting sperm whales (T-1773) also keeps its time on six of eight tags. On sw15_090b the later parts are not alike (r +.26, exponent -0.11, -0.41 to +0.49) and nothing can be said, and on sw15_100b the push gets shorter if anything (-0.12, -0.23 to +0.01). **So does the noise of a tag that floats up without a whale** (`honest.py`): r .95 between beats with short and long gaps in the part that was not used to align them, against .26 to .99 on the whales. A tag at 10 samples a second rings in a narrow band, and noise aligned on itself looks like a beat. In the blue whale the record is flat before each beat, which such noise is not. But for sperm whales this adds nothing to the question of the heart.

## What was known

A search of the literature by an agent, one evening, mostly in abstracts. We found nobody who had measured the length of a heartbeat against its rate within the dives of a whale, dolphin, seal or penguin. Older papers that we could not open may have.

- In people holding their breath with the face in water the time of throwing out blood "shows little change" while the heart slows ([Frey and Kenney 1977](https://pubmed.ncbi.nlm.nih.gov/857356/), abstract only read). So the idea is not new, only the animal and the rate.
- [Goldbogen and colleagues (2019)](https://doi.org/10.1073/pnas.1914273116) give the QT interval of a blue whale as 1.02 s at the surface, at 32 beats a minute, and none for the dive.
- In hibernating brown bears QT goes with the gap to the power .435 over the year, and hardly within hibernation ([2025](https://doi.org/10.14814/phy2.70531)).
- Czapanskiy and colleagues name the main waves of the push and do not say how their timing behaves.

**Next decisive test.** The electrocardiogram of a diving whale, which exists for blue whales (Goldbogen 2019) and is not public as a trace. Frozen: within dives, over gaps that differ by 40% or more for two minutes, the QT interval changes with an exponent below .1 in at least 3 of 4 whales.

## Limits

- **One blue whale, two hours, ten dives.** All its beats come from still phases of ten resting dives, 35 m at the deepest.
- The gaps change with the phase of the dive, so depth and rate cannot be told apart.
- The motionless stretches were chosen by the authors by eye. The beats were found by our program.
- In the killer whale the two clocks differ by about .6 s, and we let the fit choose the shift.

## Credit

Records: **Max Czapanskiy, Paul Ponganis, James Fahlbusch, Todd Schmitt and Jeremy Goldbogen**, [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale), data CC0. Sperm whales: [S06](../../SOURCES.md#s06-depth-and-posture). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
