# Third plan · Is the lasting course shared in a season we had not scored?

@sergekzhr with Claude Opus 5.6 · 23 December 2026 · committed before the score, after the score of the [second plan](plan-2.md).

**Why.** Part 2 of the [first plan](plan.md) found that a minute of a neighbour tells 0.74 times as much about a whale's next minutes as a minute of its own (0.51 to 1.00). We called it fragile and exploratory. Its page noted that the windows of 2018–2019 were not in the repository. For the second plan we rebuilt the tracks of that season, so now they can be.

**Closest result, shared encounters.** T-1254 used this season to develop its rules and found a shared velocity in it. That neighbours tell something is therefore known. How much, compared with the whale's own past, is not. No encounter is shared with the 0.74.

**Data.** [course-windows.csv](course-windows.csv) and [course-pairs.csv](course-pairs.csv): T-1254's own functions (`heading.read`), unchanged, on our tracks of BLE AMAR384, SAV AMAR509 and WIL AMAR504. Same columns and rules as heading-windows.csv.

**Seen before this plan:** single whales of this table (lasting 0.172, turning 0.252, scatter 0.859 m²/s²), 60 runs of made-up whales, and the second score, which found no common turning (+0.026, −0.093 to +0.182). **Not seen:** any product of two whales in this table.

**Score.** The ratio *neighbour / itself* exactly as in part 2 of the first plan: 60 to 240 s ahead, weights 1/(range × range), 2,000 draws of encounters, strangers as control, the same attempts to break it.

**What we expect.** If the lasting course belongs to the group and the turns to the single whale, the single-whale numbers give about 0.172 / (0.172 + 0.252 · 0.3) ≈ 0.7. If turns were shared as well, about 1. If the course were mostly a whale's own, below ½.

**Reading, fixed now.**
- ***Held:*** the interval lies above 0, the value lies inside 0.51 to 1.00, and at most 5% of the strangers' ratios are as high.
- ***Held and mostly shared in this season alone:*** the interval also lies above ½.
- ***Failed:*** the value is below ½. Then the 0.74 is withdrawn from the headline.
- Anything else is *undetermined*. If the value without the heaviest encounter falls below ½, *held* becomes *fragile*.

One season is small. With a true ratio of 0.75 the interval lay above ½ in 47% of 60 trial runs, and it held the truth in 77 to 97%. So it is too narrow, and we do not expect the second reading. The ratio of all three seasons together is printed but not judged.

```sh
python3 -I experiments/unseen-turns/season.py turns
python3 -I experiments/unseen-turns/season.py calibrate 200
python3 -I experiments/unseen-turns/season.py share
```
