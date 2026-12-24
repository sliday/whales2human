# T-1977 · The main tide carries hunting whales on their common course

**Ruled out as the main cause, for the tide of 12.42 hours only.** A current locked to that tide accounts for no more than about a quarter of what the whales share, or half of the common speed. Daily tides and tides that lose their phase within days are not ruled out.

At Blake Escarpment (BLE) whales that hunt at the same time [tend to swim the same way](../../discoveries/shared-course.md). A current could do that without any whale minding another.
The main tide of this coast (M2) turns every 12.42 hours, on the clock, for months. If it carried the whales, whales of different days would swim alike at the same phase of the tide. They do not.

Owner @abarsegov, with a Claude Code agent. The question came from @yesetsissenov. Rules fixed in a [plan](../../experiments/adeon/tide-plan.md) before the two test seasons were scored by the tide. The plan was committed at 23:26 UTC and scored within minutes, so the order rests on our own time stamps. The recordings had been used for the common course before.
Corrected on 23 December 2026 after an independent recount by @siriusfreak, who reproduced every number and found the first wording too wide.

> **Range corrected on 2026-12-23, the verdict stays.** Our programs made whales slightly too near and too slow, as @GusevV1987 [found](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637). With the [right range](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/adeon/range-fix.md) the tide of 12.42 hours gives -0.013 (p .84) and +0.024 (p .27) in the two test seasons, and with the careful limits is excluded from 0.04 and 0.14 up. Half of the shared velocity, the planned limit, is 0.101 and 0.219 then ([output](../../experiments/adeon/range-fix/tide-careful.txt)). The numbers below are as first scored.

## Result

Shared velocity in m²/s² per component. A tide that carries all whales would give the same value in the second and third column.

| Season | Whales at the same time | Whales of different days, by phase of the tide | Strongest tide still allowed | Half of the shared velocity, the planned limit |
| --- | --- | --- | --- | --- |
| 2019-2020, test | +0.173 | -0.012 | below 0.04 | 0.087 |
| 2017-2018, test | +0.422 | +0.017 | below 0.12 | 0.211 |
| 2018-2019, development | +0.166 | -0.006 | below 0.03 | |

**In speed the limits are weaker than they look.** Shared velocity is a square. 0.04 of 0.173 and 0.12 of 0.422 are 23% and 28% of it, but 48% and 53% of the common speed. A tide of 0.04 is a current with a peak near 0.3 to 0.4 m/s, one of 0.12 near 0.5 to 0.7 m/s. The reviewer notes that such tides in deep water are usually far weaker, so this rival was unlikely from the start.

The shared velocities in the table pool four sites, as in the plan. BLE alone gives +0.167 (0.039 to 0.259) and +0.412 (0.321 to 0.487), so half is 0.084 and 0.206. The verdict is the same.

Both test seasons pass, with 44 and 40 station-days. A station-day lasts about 1.2 to 1.5 hours in the middle, so each is one look at the tide, whatever the number of pairs. The limits leave a tide wrongly excluded in 5% of cases. By the letter of the plan the first limit is 0.01, because the value happened to fall below 0. We made it more careful after the score and count such values as 0.

**The method can see a tide.** We gave every day of the development season a random shift in time and planted a tide of 0.09, half of the shared velocity there. It came back as +0.03 to +0.16 in 90% of draws. Without a tide 90% lie between -0.01 and +0.02.

**The daily tides are not ruled out in 2017-2018.** K1 (23.93 h) could be as strong as 0.36 and O1 (25.82 h) 0.23, both above half of the shared velocity. K1 also has the largest value of ten looks, +0.10 (p .01), and -0.01 in 2019-2020. That period cannot be told from habits that follow the sun. The other half-day tides, S2 and N2, stay below half in both seasons.

## A second prediction failed

In the development season the common course seemed to swing within a visit: whales 12.4 hours apart swam alike (+0.137), whales 6.2 hours apart did not (-0.032). We predicted the same difference for the test seasons. It is **-0.012** (-0.153 to 0.079) instead of +0.170, from 12 runs of days. That is less than it seems. In 2017-2018 one run carries 99.8% of the weight at 12.4 hours, in 2019-2020 one carries 64%. The development interval already touched 0 (-0.003 to 0.224). The prediction failed, and the test was too thin to say more.

## What stays open

- **Tides inside the ocean** can lose their phase within days, and this test would miss them. The second prediction looked for them and found none, but it is weak.
- **Daily tides**, as above.
- **Slow currents** and those made by wind were compared with an ocean model in [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522). They are far too weak in 2017-2018 and unlikely in 2019-2020.
- **Food or a slope that all whales follow** is untouched. A common course is still a shared situation and no evidence that one whale listens to another.

[Commands](../../experiments/README.md#a-tide-instead-of-whales) · [Scores](../../experiments/adeon/tide-score.txt), [careful limits](../../experiments/adeon/tide-careful.txt), [hours apart](../../experiments/adeon/tide-lags.txt), [this site alone](../../experiments/adeon/tide-same.txt) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
