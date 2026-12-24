# Plan · Do whales join in less when other whales are already calling?

@vikzh with Claude Code (Opus 5.6) · 23 December 2026 · follow-up to [T-548](../theories/current/join-cycle.md). Written before joining was compared between busy and quiet moments. Reused recordings, so any result is exploratory.

## Question

T-548 found that another voice starts a coda within 1 s after the tag wearer starts about 1.9 times as often as its own rhythm predicts. On 2 March 2015 the ratio is 1.52, on the other 13 days together 2.65 ([#1935](https://github.com/DenisSergeevitch/whales2human/pull/1935)). 2 March is also the day with the most calling by others.

**Does the ratio fall when more calls of other whales came just before, within one day?** 2 March gave the idea, so it cannot test it. The other 13 days decide.

## Already seen

- The two ratios above, the ratio of every single day, and everything on the T-548 page. There the calling of others hardly changes how often a voice starts (coefficient −0.066).
- Counts that do not show which silence ended: how busy the compared moments are, and how many follow a wearer start.
- **Not seen:** any count or fit of joining by how busy the moment was.

## Measure

The silences, risk sets and covariates are those of T-548 with one baseline per voice, built by its published program. Two things are new.

- **Busy** `b` = log(1 + codas of other voices in (t − 60 s, t − 1 s]). The wearer and the voice itself are left out. `b` takes the place of T-548's covariate `o`, which runs up to t.
- **Slope** `s`: the coefficient of cue × (b − the day's mean of b). The mean is taken over the silences that follow a wearer start, each weighted by 1 / size of its risk set. So differences between days do not enter.

Only calls before t − 1 s count. T-548's extra column for a voice's own rate runs up to t and so counts the start it predicts, in 1,617 of 1,617 starts and in none of the 102,099 silences compared with them. It is not used here.

**Size that matters: s = −0.53.** Mean `b` after a wearer start is 1.05 higher on 2 March than on the other days, and log(1.52 / 2.65) / 1.05 = −0.53. That is a ratio about half as large after three other calls as after none.

## Step 1 · Can the data show it? Run before the score

Fit the model without the slope on the 13 days. Keep all risk sets, plant a slope, redraw which silence ends at each start, 2,000 studies per world, seed 20261225. The cue coefficient differs between days, or between wearers, with SD 0.6. The slope differs with SD 0 or 0.3. Planted slopes: 0 and −0.53.

**If the rule below finds −0.53 in fewer than half of the studies, the page says so first, and a range that includes 0 counts as "too little data".**

## Step 2 · Score on the 13 days

The range is the widest of four, as in the earlier audits: profile, date sandwich, date jackknife and wearer jackknife, the last three with Student t. Only dates and wearers where `b` varies after a wearer start are counted for the jackknife and for t. The others say nothing about the slope.

For the calibrated p, the SD of the slope between days is the value in 0, 0.1, …, 1.5 whose mean date-jackknife error is closest to the observed one. p is the share of studies with slope 0 whose slope divided by its error is at least as far below 0. Four values: error by date and by wearer, in worlds where days or wearers differ.

**Two answers, fixed now:**

1. *Joining falls when others are busy.* **Supported** if the range lies below 0, all four p are at most .025, and the slope stays negative and at least half as large without the suspicious calls (check 1). **Opposite** if the range lies above 0. Otherwise **not shown**.
2. *This can explain 2 March.* **Excluded** if the range lies above −0.53. Otherwise **not excluded**.

## Checks, all reported

1. **Mislabelled calls.** Without other-voice codas whose pulse interval is within 0.10 ms of the wearer's. They may be the wearer's own, and would look like joining most in quiet minutes. T-548's rule, unchanged.
2. **Something else that changes with it.** Slopes for the voice's own rate and the wearer's rate, both up to t − 1 s, added next to `s`.
3. **Another measure.** The number of other voices heard, and all codas not by the wearer.
4. **Centring.** One cue coefficient per day. `b` centred by voice.
5. **One day.** Without 26 March 2015, which has the most starts of the 13.
6. **Penalty** 0.01 in place of 1.
7. **A cue that should do nothing.** A wearer start 3 to 4 s before in place of the last second.
8. **Plain counts.** Joins and their expected number after none and after one or more other calls.
9. **Inside 2 March.** The same slope within that day alone. It has more starts than the 13 others together. It does not decide, because one day cannot show what other days do.

A second program that shares no code repeats the slope, the errors and the four p.

## What it cannot show

- Annotators and detectors may miss more overlapping codas in busy minutes. That would look like less joining. These tables cannot tell the two apart.
- The voices are anonymous roles within a recording.
- A link in time does not show that one whale reacts to the other.

## Prediction

Not shown. I expect a slope a little below 0 with a range that includes 0.
