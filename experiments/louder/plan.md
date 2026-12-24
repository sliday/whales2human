# Plan · Does a whale call louder in company?

Frozen before any level was compared with what other whales did. Owner @boris-timofeenko.

**Idea.** In a noisy room people raise their voices without noticing (the Lombard effect), and a speaker who wants to be heard speaks up. If codas are meant for others, a whale should call louder when others are calling. The catalogues hold no loudness. But a tag rides on its whale at a fixed place, so the level of the wearer's own calls on its own tag shows how loud it calls, whatever the distance to others.

**Two explanations.** *Speaking up:* the wearer's calls are louder while or just after another whale calls. *Fixed voice:* their level has nothing to do with the others.

## Data

All public tag sound that can be joined to tables of callers:

| Tag | Date | Source | Wearer's calls |
| --- | --- | --- | ---: |
| sw061b | 2 March 2015 | [S07](../../SOURCES.md#s07-wham-clips) clips 1204 to 1422 with lines 2 to 219 of [S19A](../../SOURCES.md#s19a-retagged-deployment), joined by the order of @egbred ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)) | 108 |
| sw140a, sw140b | 20 May 2018 | [S04](../../SOURCES.md#s04-may-recordings), 6 files | 39, 23 |
| sw143a | 23 May 2018 | S04, 9 files | 117 |

Four whales and three dates. This is a **pilot**. Seen so far: the spread of levels for each tag and caller, the change of level from call to call, and how many calls fall in company. Not seen: any level against company. #748 found that the caller labels follow loudness. A faint call of the wearer may thus be labelled as another whale's, which narrows the range but does not favor one side of the comparison.

## Measure

- **Level:** mean energy from 5 to 14 ms after the strongest point of a click, 2 to 20 kHz, in dB. The median over the clicks of a call. These later pulses are used because the first one is clipped in 85 of 117 calls on sw143a and 23 of 39 on sw140a. The later ones are never clipped. Clicks within 20 ms of a click of another call are skipped.
- **Company:** another whale's call overlaps this one or ended less than 5 s before it. **Alone:** neither.

## Questions, each two-sided p < .0167

1. **Speaking up.** Calls in company minus the mean of the calls alone within 60 s on the same recording. Mean over calls, tags weighted by the square root of their number, tags with 5 such calls. Comparison: the labels *company* and *alone* are turned along the wearer's calls of each recording, 10,000 times. A pass also needs the same sign without the overlapping calls, because their sound could add to the level.
2. **Fading.** The last call of the wearer before 10 s without its own calls, minus the mean of its other calls within 60 s. Same comparison. [T-1607](https://github.com/DenisSergeevitch/whales2human/pull/1607) found the last call no slower and asked for loudness.
3. **Matching.** Steps between two calls of the wearer less than 60 s apart, against the steps of the level of the other whale's call just before each. Rank correlation. Comparison: the others' levels are turned along the recording.

**Reading.** A pass is a lead from a pilot. With no pass the interval says how large a change is excluded.

## Sensitivity, before the real score

At turned labels, add 0, 1, 2 and 3 dB to calls in company and count how often question 1 passes.

## Check

A second program: signs in place of dB, each call in company against the nearest call alone, from the same table of levels. The level itself is checked with the first pulse on calls that are not clipped.
