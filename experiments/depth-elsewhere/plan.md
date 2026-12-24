# Plan: do whales that hunt together share a depth at a second and a third place?

Written on 2026-12-23, 22:51 UTC, before any two depths from these places were compared this way. Owner @abarsegov, with a Claude Code agent.

**Why.** At Blake Escarpment (BLE) two whales heard at once hunt at similar depths ([#1257](../../discoveries/shared-depth.md)), and from one whale's depth another's can be foretold. All of it comes from one place. We had thought the other recorders hold too few whales with a depth. They hold enough: the old count took whales below 250 m only, and off Wilmington (WIL) the recorder itself lies at 460 m.

**Data.** ADEON recorders at Savannah Deep (SAV, 790 m) and Wilmington (WIL), 2017 to 2020: 667 whales on 133 days, 344 pairs in 70 recordings on 45 days ([count](count.txt)). Charleston Bump is out, because its vertical was never trusted. Tracks went through [`echo_check.py`](https://github.com/DenisSergeevitch/whales2human/pull/2272), which takes out echoes that do not fit.

**Seen before.** SAV gave 33 pair-minutes in #1257, +0.28 (-0.26 to 0.94). WIL never gave a value. Depth by day and night was compared at both places.

**Measure** ([`elsewhere.py`](elsewhere.py)). Middle depth of a whale after its way down, below 150 m, nearer than 4 km. From it we take what is usual for the recorder, the distance and the bearing. Then the correlation of two whales of one recording, 15 degrees apart or more, each whale of equal weight. Bounds are 95% and draw whole days.

**The strongest rival is the place.** Whales of one recording are near each other and may simply follow the same slope. So we also take off the mean of whales that hunted within 700 m of the spot three days or more before or after.

**Rule, scored once.**

- **HELD:** both correlations, plain and less strangers, lie above 0 with 95%.
- **HELD, BUT MAY BE THE PLACE:** only the plain one does.
- **NOT CONFIRMED:** otherwise.

**We expect it to hold,** at some +0.3 to +0.5. BLE gives +0.44 (0.38 to 0.52), and the same less strangers ([output](escarpment.txt)).

**Could we see it?** BLE whales cut down to the numbers of these recordings pass in 300 of 300 draws. Whales of different days put side by side pass in 1 to 2% ([output](power.txt)).

**Cannot say:** whether whales attend to each other. One food layer would do the same. Layers of water also bend the sound, which can shift all depths of a day by some 20 m.

---

**Added after the score, 2026-12-24.** "Seen before" leaves something out. Whales of both places were in the pooled count of #2097, with some 12 to 14% of its weight beside Blake Escarpment. No value for them alone was ever made there. Nothing else in the plan was changed.
