# Packet 03, after the masked counts were shown

**Answer: no, I would have changed no reading.** The plan's counts (15, 11, 16, 4, together 46 hunts of 8 listeners) are the ones calc.py gave
on its first run, before I saw them. choices.md, calc.py and result.json are unchanged.

| Reading (number in choices.md) | 2003-09-10 | 2018-05-20 | 2019-08-29 | 2021-08-03 | All | Listeners | Slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **As in choices.md** | 15 | 11 | 16 | 4 | 46 | 8 | +0.296 |
| 8b. Companion: whole hunts only | 13 | 10 | 16 | 4 | 43 | 8 | +0.167 |
| 8c. Companion: whole hunts of at most 70 min | 13 | 10 | 12 | 4 | 39 | 8 | +0.175 |
| 7. Usual rate from baseline hunts | 15 | 11 | 15 | 4 | 45 | 8 | +0.413 |
| 15b. Usual rate minute by minute | 15 | 11 | 16 | 4 | 46 | 8 | +0.326 |
| 5. TS minutes are not baseline | 15 | 11 | 16 | 4 | 46 | 8 | +0.296 |
| 5. No baseline rule at all | 15 | 11 | 25 | 4 | 55 | 8 | +0.201 |
| 4. No shared-click rule | 17 | 12 | 20 | 8 | 57 | 9 | -0.006 |
| 4. Shared-click rule only on T-1229's own dates (2018, 2021) | 17 | 11 | 20 | 4 | 52 | 8 | -0.004 |
| 1. Depth filter of 20 m on the clicks | 15 | 11 | 16 | 4 | 46 | 8 | +0.286 |
| 2. Record starts at the first click | 14 | 10 | 16 | 3 | 43 | 8 | +0.042 |
| 12. Companion hunted at all in the 20 min | 15 | 13 | 19 | 10 | 57 | 9 | -0.166 |
| 12. Companion hunted all 20 min | 3 | 4 | 11 | 0 | 18 | 4 | +0.248 |
| 10. No 5 s delay | 15 | 11 | 16 | 4 | 46 | 8 | +0.300 |

"2. Record starts at the first click" treats the first run of every tag as starting unseen.

## What the counts settle

- They speak against these readings: whole hunts only for the companion (8b, 8c), a baseline usual rate (7), no baseline rule (5),
  no shared-click rule or one on 2018 and 2021 only (4), the record starting at the first click (2), other limits than 10 minutes (12).
- They cannot tell apart readings that give the same 46 hunts but another slope: usual rate minute by minute (+0.326), no 5 s delay (+0.300),
  a 20 m depth filter (+0.286), TS minutes left out (+0.296). Here I keep my first readings, because the text favours them, not the counts.
- Each reading was changed alone. Two changes together could also give 46, so a match in counts does not prove every reading right.
