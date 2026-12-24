# Plan: does the hunting depth that whales share fade with the distance between them?

Written on 2026-12-24, 00:38 UTC, before any two depths of the test seasons were compared by distance. Owner @abarsegov, with a Claude Code agent.

**Why.** Whales heard at once hunt at similar depths ([#1257](../../discoveries/shared-depth.md)). A wide layer of food would do that, and so would something small that only near whales have in common: one patch, or each other. The two differ in reach. At Blake Escarpment (BLE), 2018 to 2020, the likeness is +0.6 to +0.7 within 2 km and +0.1 to +0.2 beyond 3 km ([output](development.txt)). We looked there first and chose 2 and 3 km there, so that proves nothing yet.

**Others asked about distance with tags.** In the Gulf of California whales nearer than 3 km shift their depth over the day together and whales 3 to 20 km apart hardly do ([#2040](https://github.com/DenisSergeevitch/whales2human/pull/2040), @katymyk), and only near whales share the depth of a single dive ([#1603](https://github.com/DenisSergeevitch/whales2human/pull/1603), @Danikanik). There the near whales were one group of four, tagged a week before the others. Here near and far pairs come from many days.

**Data.** All ADEON seasons that did not raise the question: BLE 2017 to 2018 (ble508, ble501), Savannah Deep and Wilmington 2017 to 2020. 1,234 pairs on 52 days ([count](count.txt)). BLE carries most, and nearly all of the far pairs.

**Seen before.** The likeness of all pairs together is known and published for these seasons. How it changes with distance was never looked at.

**Measure** ([`distance.py`](distance.py), [`whales.py`](whales.py)). Middle depth of a whale after its way down, less what is usual for the recorder, the range and the bearing. The place of a whale is its middle bearing and range. Pairs are whales of one recording, 15 degrees apart or more, **that both click for 30 s or longer at the same time**. Without that one whale heard twice in a recording of 20 minutes could pass for a near pair. Correlation, every whale of equal weight, 95% by drawing days.

**Vote, scored once.** The likeness of pairs nearer than 2 km less that of pairs 3 km apart or more, counted twice: plain, and less the mean of whales that hunted within 700 m of the spot three days or more before or after.

- **HELD:** both differences lie above 0 with 95%.
- **NOT CONFIRMED:** otherwise.

**We expect it to hold.** BLE 2018 to 2020 gives +0.47 (0.32 to 0.63) and +0.52 (0.36 to 0.67).

**Could we see it?** With depths drawn anew at the places of the test whales, likeness 0.70 side by side, 0.45 at 2 km and 0.12 at 4 km, the plan holds in 83% of draws. With the same likeness at every distance it holds in 4% ([output](power.txt)).

**Weak point.** One day holds 52% of the weight of the far pairs. We print the difference without it.

**Without a vote:** the six steps of distance, whales of other days at near and far places, the change with every doubling of the distance when the ranges of both whales are allowed for (two whales at one range share the errors of that range), and each season with ten far pairs.

**Cannot say:** whether whales attend to each other. A patch of food a few kilometres wide would do the same.
