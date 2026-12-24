# Plan: do whales that hunt already foretell how deep the next one goes?

Written on 2026-12-24 and frozen before any stop of the test whales was compared with the depth of others.

**Question.** A sperm whale on its way down is first heard at about 150 m. Others hunt there already. Does their depth, known before the newcomer is heard, foretell the depth at which it stops? Then the clicks of some whales would tell the next move of another.

**What is known already.** Whales of one recording hunt at similar depths ([T-1257](../../discoveries/shared-depth.md)), in these recordings too. So we expect a yes. New is the order in time: the hunters' depth is taken before the newcomer's first click, and the newcomer has not chosen its depth yet. A likeness could also arise the other way round, or only while they hunt.

**Development.** Blake Escarpment, October 2018 to November 2020 (`ble384`, `ble705`): 773 whales on their way down, 199 of them while others hunted. Slope 0.50 (0.21 to 0.69): where the others hunt 100 m deeper, the newcomer stops 50 m deeper.

**Test, once.** The other nine recorders: Blake Escarpment December 2017 to October 2018, Savannah Deep, Wilmington, Charleston Bump. 571 whales on their way down, 143 while others hunted, on 24 days. For 46 of the 143 the stop is seen. 118 of the 143 come from one recorder on 7 days, so this is mostly a test in another season.

- **Newcomer:** a whale with a steady way down at the beginning of its track (0.6 to 2.2 m/s, 60 s and 60 m or more). Stop: middle depth from the end of the way down, if a minute or more of it is seen. Otherwise the whale went deeper than its last depth, and counts as that.
- **Hunters:** whales 15 degrees or more away, after their own way down, with two steps of 20 s before the newcomer's first click, heard on for 30 s after it. So they are other whales. Their middle depths are averaged.
- **Usual stop:** by site, night, distance, and the bearing at Blake Escarpment, because the sea floor slopes.
- **Score:** slope of the stop on the depth of the hunters less what is usual for hunters at the site, in a normal model that knows about stops not seen. 95% by drawing whole days.
- **Held** if the lower bound is above 0. Otherwise not confirmed.
- **Would it be found?** With the places, times and hunters of the test and stops drawn anew: see [power.txt](power.txt).
- **Also reported:** the gain of the forecast with slope and spreads frozen from development, in log likelihood for each newcomer. It holds in only a third of draws at a true slope of 0.5, so it decides nothing.

**A yes would not show listening.** A layer of food that all find would do the same. It would show that the clicks of whales tell where the next one will stop.

Program: [newcomer.py](newcomer.py). Tables: [development.csv](development.csv), [test.csv](test.csv). Numbers: [count.txt](count.txt). Tracks went through `echo_check.py` of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272).
