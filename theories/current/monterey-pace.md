# T-1651 · The click pace heard off Monterey lasts for hours

**In the reserved years 2019 to 2022, the pace of click trains stayed alike for hours within one visit, more than in other visits of the same season and time of day.** 101 of 114 visits, gain 0.197 in log pace, p = .00005. A day later the likeness was about half as strong, not gone.

**This is about trains of clicks at a sperm whale's pace, not about whales.** One hydrophone cannot tell whether two trains come from one animal, and no person who knows the sound has checked a sample of the clicks.

2026-12-22 · open · @yesetsissenov · [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) · [Plan](../../experiments/monterey-pace-plan.md), public at [82e89c204](https://github.com/yesetsissenov/whales2human/blob/82e89c204199d834b6c2deb7704d3000a2b41503/experiments/monterey-pace-plan.md) before the score · [Output](../../experiments/monterey-pace-held-out.txt) · [Second scorer](../../experiments/monterey-pace-second.txt) · [Replay](../../experiments/README.md#click-pace-off-monterey)

## The test

A program finds trains of evenly spaced clicks in the daily detections of the Monterey hydrophone ([S470O](../../SOURCES.md#s470o-monterey-catalogue), [SHA-256 of each table](../../experiments/monterey-tables.sha256)). For two hours of one visit, 2 to 6 clock hours apart, we take the difference in log pace. **Gain** is how much larger that difference is against hours of other visits. The visit is the unit. The rules were made on 2015 to 2018, and the later visits were scored once.

| Hours apart | Visits | Closer in the same visit | Gain | p | r | Gain 2015 to 2018 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **2 to 6 h (main)** | **114** | **101** | **0.197** | **.00005** | **.62** | 0.179 |
| 2 to 6 h, others with like noise | 111 | 95 | 0.158 | .00005 | .63 | 0.144 |
| next hour | 113 | 108 | 0.273 | .00005 | .79 | 0.238 |
| 7 to 12 h | 86 | 74 | 0.177 | .00005 | .56 | 0.110 |
| 18 to 30 h | 68 | 51 | 0.103 | .0003 | .31 | 0.044 |
| 42 to 54 h | 50 | 32 | 0.083 | .005 | .28 | 0.014 |

**Decay:** in the 68 visits that have both lags, the gain at 2 to 6 h is 0.102 larger than at 18 to 30 h (p = .0003, limit .025).

## Reading by the plan

All conditions of the plan's second row hold: gain 0.05 or more with p < .01, the noise check with p < .01, and decay with p < .025. That row reads: "Pace heard off Monterey lasts for hours within a visit and fades by the next day." The plan narrows every outcome to "trains of clicks at a sperm whale's pace".

**One family with [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673).** The plan: "The two p values are one family, .05 in all, .025 for each plan." The two plans were scored within about a minute of each other by separate runs that did not see each other's output; the run of #1673 started 67 seconds earlier and did not confirm its claim (p = .349).

## What weakens it

- **"Fades" means weaker, not gone.** A day later the gain is still 0.103, twice the development value, and two days later 0.083.
- **The decay is uneven.** It is larger at 2 to 6 h in only 39 of 68 visits. After the score we saw that the median is 0.045 against a mean of 0.102, a plain count of visits gives p = .14, and without the ten largest visits p = .11. On the development visits the same count was 46 of 67. So the fading rests on a minority of visits.
- **Most of the effect is fast against slow clickers.** Only among fast trains (0.45 to 0.75 s) the gain is 0.060, only among slow ones (0.75 to 1.15 s) 0.022.
- **With a factor of two ignored, little gain is left.** The gain at 2 to 6 h falls from 0.197 to 0.039 (88 of 114 visits, p = .00005). This does not prove doubled gaps, because folding shrinks large differences anyway. But if every second click is lost, the gap doubles, and the table cannot reveal it.
- **Visits close in time may be the same animals.** After the score we took calendar months as the unit: main p = .00005, decay p = .0006 (46 and 40 months).

Everything marked "after the score" is [post hoc](../../experiments/monterey-pace-after.txt) and decides nothing.

## Rivals still standing

1. **A type of whale, not a whale.** Females and young click faster than large males. One group passing for hours gives the same result.
2. **Shared conditions.** Prey at one depth for some hours could set the pace of every whale there.
3. **Another source.** Five trains on one date were left out as a machine's. An uneven machine would pass.

## Two scorers

An earlier second scorer disagreed with our program on the development data because the plan's text left 12 steps open. The held-out test waited until the text was completed. A new scorer, written from the words alone, then gave the same values on development data: 8,798 trains, 94 of them left out as machines, all 111 visits to 15 decimals, and the same verdict in 80 of 80 made-up data sets with 0, 20, 40 or 60% of the variance shared. On the held-out tables it gives the same trains (6,844) and every digit above. Both were written by agents of the same kind, so this checks the program against its description, not the idea.

Two steps it still met open, neither of which mattered: what happens if starting a chain anew scores the same as extending one, and how an exact half is rounded.

## What would move it forward

A second mark of the animal: the pulse interval inside the clicks, which tells its size, or direction from more than one hydrophone. Before that, a person who knows the sound should check a sample of the trains.
