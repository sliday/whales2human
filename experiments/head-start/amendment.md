# Amendment 1, 24 December 2026: planted effects and the forecast check

Post hoc. Written after the score was known and after the [review of #2528](https://github.com/DenisSergeevitch/whales2human/pull/2528#pullrequestreview-6490102349) found three faults.
The rules below were committed before any corrected number was computed. [plan.md](plan.md) is left as it was frozen. All earlier outputs stay in [results](results/).

## The three faults, checked on the reviewed code

| Fault | What we found when we checked | Verdict |
| --- | --- | --- |
| **1.** Planted listeners stop after the companion's *real* end, not its end in the made-up world | With every listener planted, only 51% end within five minutes after the companion's made-up end. In 10% that companion was already silent when the listener began. 48 companions are listeners themselves and could be planted too. The listener never saw that, and in 24 cases came before its companion in the old order | Valid |
| **2.** The forecast compares a hunt with the mean of the whale's *other* hunts, later ones included | 64 of 89 forecasts used a later hunt, 25 of them nothing else. The [plan](plan.md#checks-reported-whatever-they-show) itself asked for this, so the fault is in the plan and not only in the code | Valid |
| **3.** Weights in the fit on the other dates use the spread of hunts on the left-out date | Making only the left-out hunts more uneven moves that fit, for example from +0.019 to +0.027 without 2010-08-16 | Valid |

## What does not change

The slope, both p, the 95% range and the planned checks other than the forecast. None of them uses planted effects or the forecast.
Their weights come from all dates, as the plan says. That is right for describing these dates, and every dealt or moved draw keeps each whale's set of hunt lengths and so its weight.

Two numbers in the frozen rule were *chosen* with the faulty planted effects: p ≤ .10 for moved clocks and the line at −0.08. Both stay as frozen. Their stated meaning is checked again below.

## Corrected rules

**1. Made-up worlds.** Each world is built whole and then scored as if it were the real one.

- Starts stay. Each whale's hunts are dealt as in the plan, and a hunt takes its own clicks along to its new start.
- On each date hunts are then taken in the order they begin. The companion is found by the plan's row rule *in the made-up world*: its latest run, with a click in the last 60 s. A companion begins earlier, so its end is already settled, planted or not.
- With the given chance the listener ends 0 to 300 s (uniform) after that made-up end. As before the hunt must last 600 s and fit before the listener's next run, and in one version it may only get shorter. Where a hunt is lengthened the whale is taken to click throughout.
- Rows, head starts, weights and the slope are then worked out from the made-up world alone.

2,000 worlds a line. For the first 400 the whole frozen rule is applied, with 199 dealt and 99 moved draws and 999 draws of dates.
To show what the end point alone does, we also give the slope with the old rows and weights and only the end corrected.

**2. Forecast.** At a listener's first click only its *earlier* rows of that day may be used. They are over by then.

- *Main version.* Predicted hunt = mean of the earlier rows' hunts, plus slope × (head start − mean of the earlier rows' head starts). No earlier row, no forecast.
- *Second version.* The same, but a first row uses the plain means of hunts and head starts over all rows of the other dates. Every row gets a forecast.

Whether a hunt qualifies at all is known only when it is over. So this is a forecast of the length of hunts that turn out to qualify.

**3. Weights.** For each left-out date the spread and the weights are worked out from the other dates only. This holds for the forecast and for the slope without each date.

## What may be claimed, fixed now

- The verdict of the frozen rule is stated as before, together with what −0.08 stands for in the corrected worlds.
- A share of listeners is called *unlikely* only if a slope as high as the one seen, or higher, comes up in **under 5%** of its corrected worlds, both when hunts only get shorter and when they may also get longer.
- If no share passes, the page says that the test cannot exclude the habit at all.

## Commands

```sh
"${P[@]}" experiments/head-start/amended.py "$D/S429C/clall.txt" --test        # the three faults are gone, no results
"${P[@]}" experiments/head-start/amended.py "$D/S429C/clall.txt"               # corrected planted effects and forecast
"${P[@]}" experiments/head-start/recount_amended.py "$D/S429C/clall.txt"       # second program
```

The [second program](recount_amended.py) builds on [recount.py](recount.py) and shares no code with the first. It lays the clicks of each made-up world out one by one and reads them again. It repeats the forecast, the slope without each date and, with 500 worlds a line, the planted slopes.
The same agent wrote both.

## Added after the rerun

The rules above were not changed. What came out:

| | First version | Corrected |
| --- | --- | --- |
| Slope, both p, 95% range | +0.012, .69 and .68, −0.033 to +0.087 | the same |
| Verdict of the frozen rule | Not supported | Not supported. Both comparisons fail, and that needs no planted effect |
| Slope without each date | −0.015 to +0.021 | the same to within 0.001 |
| Forecast of a left-out date | 20.17 → 20.47 min², 89 hunts, better on 2 of 12 dates | 24.41 → 24.75, 64 hunts, better on 2 of 12. With first rows 24.12 → 24.53, 94 hunts, better on 3 of 15 |
| Slope if all listeners do it | −0.16 to −0.22 | −0.24 to −0.34 |
| Slope as high as seen if three quarters do it | 2.2% / 0.3% | **7.2%** / 1.4% |
| The same if half do it | 9% / 4% | **19% / 8%** |
| Both comparisons pass if half do it | 34% / 47% ([plan](plan.md#decision)) | 12% / 23% |
| The same if all do it | 58% / 92% | 64% / 94% |

Pairs of numbers are for hunts that only get shorter / that may also get longer.

**Claims withdrawn.** "Three quarters or more is unlikely" fails the 5% rule above. So does the plan's reading of its verdict, "half or more is unlikely":
the line at −0.08 stands for half of the listeners only if hunts may also get longer (−0.08), and not if they only get shorter (−0.05). Of the shares we tried only *all listeners* is excluded.

**What moved it.** If a quarter or half of the listeners do it, the slope is now flatter: −0.02 and −0.05 when hunts only get shorter, before −0.04 and −0.08. If three quarters do, it is about as steep but scatters more, 0.09 against 0.07.
If all do, it is steeper. Rows are now found in each made-up world. Hunts that end sooner leave fewer companions still clicking, so there are about 77 rows when all listeners do it and 92 when none does.

**Speed, no change of rules.** After the first run we made both programs faster. A comparison now stops once it can no longer pass, which gives the same decision, and random numbers are drawn in another order.
[The first run](https://github.com/venglov/whales2human/tree/4d5357033571f6274051ae185aa01423cc0eabf0/experiments/head-start/results) had 7.2% / 1.6% for three quarters and 20% / 9% for half. The forecast is the same to the last digit.
The second program gives the same forecast, and 7.6% / 1.0% and 21% / 10% from 500 worlds a line.
