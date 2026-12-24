# Plan: does the depth of a hunting whale foretell how deep another whale hunts later?

Written on 2026-12-24, 01:14 UTC, before any earlier whale of the test seasons was compared with a later one. Owner @abarsegov, with a Claude Code agent.

**Why.** Whales heard at once hunt at similar depths ([#1257](../../discoveries/shared-depth.md)). That is no forecast yet. A forecast needs one whale now and another whale later. The trouble was always that the later whale may be the same one. Here it cannot be: it is too far from the earlier whale for the time between them.

**Measure** ([`ahead.py`](ahead.py), [`whales.py`](whales.py)). Hunting depth of a whale: the middle of its depths after its way down, less what is usual for the recorder, the range and the bearing. A pair is an earlier and a later whale of one recorder. The later one is first heard 1 to 45 minutes after the last click of the earlier one, and lies farther from it than 2.5 m/s for this time and 300 m. Correlation of the two depths, every later whale of equal weight, 95% by drawing days.

**Where the question arose.** Blake Escarpment (BLE), November 2018 to 2020: +0.30 (0.17 to 0.42), 1,009 later whales on 60 days, and +0.21 (0.11 to 0.32) less the usual course of the day and strangers at the spot ([output](development.txt)). We looked at several speeds and waiting times there. It proves nothing yet.

**Test.** All other seasons: BLE 2017 to 2018, Savannah Deep and Wilmington 2017 to 2020. 634 later whales on 50 days ([count](count.txt)).

**Seen before.** The likeness of whales heard at once in these seasons, also by distance. On 10 and 11 September 2018 at BLE we saw how the depth of all whales went up and down over the day, so for these two days the answer can be guessed. They hold most of the pairs. That is why the second vote leaves them out.

**Votes, scored once.** Each must lie above 0 with 95%:

1. All days.
2. Without 10 and 11 September 2018: 234 later whales on 48 days, the heaviest day has 18% of the weight.
3. Depth less the usual course of the day at the recorder, and less whales that hunted within 700 m of the spot three days or more before or after.

**HELD** if all three do, **NOT CONFIRMED** otherwise.

**We expect it to hold.** With depths drawn anew at the places and times of the test whales, the plan holds in 96% of draws if the likeness is as at first seen (0.62 side by side, fading over 3.5 km and 70 minutes), in 80% if it is 0.35, and in 1% if there is none ([output](power.txt)).

**Without a vote:** by waiting time, by distance, by recorder, and the squared error that the earlier whales take off the depth of the later one, with the coefficient taken from the first seasons.

**Cannot say:** whether the later whale heard the earlier one, or used it. A layer of food that both visit would do the same. Nor whether the earlier whale tells more than the later one's own past, because we do not know the later whale's past.

---

**Correction, added after the score on 2026-12-24.** The first sentence is wrong. [`moves-together/review.py`](../moves-together/review.py) had already foretold the depth of whales in these seasons from earlier whales too far away to be the same one: -4% (-6 to -1) of the squared error. We had forgotten it. So this is a repeat by a stricter rule on recordings whose answer was known in outline, and no independent confirmation. Nothing else in the plan was changed.
