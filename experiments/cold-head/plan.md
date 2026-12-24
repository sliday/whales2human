# Plan · Does the voice of a whale change with depth and after a deep dive?

Frozen before any pulse interval was compared with depth or with a dive. Owner @boris-timofeenko.

**Idea.** A click of a sperm whale is a row of pulses. The sound runs back and forth through the oil in the whale's head, and the time between two pulses (**IPI**) is that path divided by the speed of sound in the oil. The speed rises with pressure and falls with warmth ([Goold, Bennell and Jones 1996](https://doi.org/10.1016/0967-0637(96)00066-0)). So the IPI is a thermometer in the head of the whale.

Clarke ([1970](https://doi.org/10.1038/228873a0), [1978](https://doi.org/10.1017/s0025315400024395)) proposed that the whale cools this oil to sink and warms it to rise. A head that has just been deep would then still be cold, and its IPI shorter.

**Why it matters here.** Many tests of this project use the IPI as the voice that tells whales apart. If it moves with depth or with the last dive, one whale can look like two. [Bøttcher and others (2018)](https://doi.org/10.1121/1.5047657) found a spread of about 0.2 ms inside one whale that depth does not fully explain. We ask how much comes from depth and how much from the last dive.

## Data

The wearer's own codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) (`Focal` = 1, without sw133b and without codas credited to two wearers), with the IPIs of the table, and depth from [S06](../../SOURCES.md#s06-depth-and-posture). A coda has one value, the median of its IPIs. Values more than 5% from the median of the tag are left out, since they are likely half or double readings.

Seen so far: median and spread of the IPI for each tag (inside a coda 0.01 ms, 0.3%), the range of depths, and how many codas come soon after a deep dive.

- **After a deep dive:** the whale was deeper than 300 m less than 15 minutes before.
- **Rested:** it was not deeper than 300 m in the 30 minutes before. Other codas are not used in question 2.

## Questions, two-sided p < .025 each

1. **Depth.** Slope of ln(IPI) on depth inside a tag, rested codas only, tags with 10 of them that span 80 m or more. Expected sign: shorter with depth.
2. **Cold head.** Codas after a deep dive minus rested codas of the same tag within 25 m of depth. Tags with 5 such codas. Expected by Clarke: shorter.

For both: mean over the tags of a date, then over dates. The 95% interval is a t interval over dates.

**Comparison.** In question 1 the depths, in question 2 the labels *after a deep dive* and *rested*, are turned along the codas of each tag by a random number of codas, 5,000 times. This keeps runs of codas with like IPIs whole.

**Amended before any real score.** The first version flipped the signs of dates. The planted sets showed that it could never pass: with 6 dates or fewer the smallest p is .031, above our limit.

**Reading of question 2.** *Cold head supported:* p < .025 and shorter. *Not cold:* the interval lies inside ±0.5%. *Undecided:* anything else. We could not get the figures that turn percent into degrees, so we give percent.

## Sensitivity, before the real score

The label *after a deep dive* is turned along the codas of each tag, then these codas get an IPI shorter by 0, 0.25, 0.5 and 1%.

## Check

A second program with ranks inside the tag, single clicks in place of the median of a coda, and vertical speed and time since the dive as rivals.

## What it cannot show

Codas come from above 260 m. What the head does at 800 m is not heard here. The IPI also depends on air and muscle around the oil.
