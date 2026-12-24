# Plan: is the even step from click to click a scan or a gaze?

Written on 2026-12-23 by an AI coding agent under the direction of @boris-timofeenko, before any turning was set against a speed.

**Question.** A searching sperm whale turns its nose sideways by about 0.4 degrees from click to click, however fast it clicks ([T-1894](../../theories/current/scan-step.md)). Two readings are open. A *scan*: the turning is set by the clicks. A *gaze*: the whale keeps its nose on one thing at a distance r while it swims past. Then the nose turns at a rate U sin(a) / r, with U the speed of swimming and a the angle between path and thing. The clicks wait for the echo, so their gap grows with r, and turning times gap stays the same by geometry.

**What tells them apart is the speed.** In a gaze, at a given gap, a whale that swims twice as fast must turn its nose twice as fast: slope +1 of the logarithms. The same holds for a whale that follows a path of a given curve and has its nose along the path. If the clicks set the turning, the speed does not matter: slope 0.

**Data.** The windows of 20 s of T-1894 on the 20 tags of its first plan, with the right clicks for sw16_134a. All spent on the tie of turning and clicks. The speed is new.

**Speed.** Change of depth over the sine of the tilt of the nose, only where the nose is more than 20 degrees up or down in the window and in both its halves, and the speed comes out between 0.3 and 5 m/s. Dives with 4 such windows, tags with 25.

**Measure.** Within dives, depth, place in the dive and tilt (signed, size, square) taken out: the logarithm of the turning sideways on the logarithm of the gap and of the speed in one fit for each tag. Tags weighted by the root of their windows. Interval over dates. The slope on the speed is divided by the trust of the speed, which comes from the two halves of each window.

**Vote.** The 95% interval of the slope on the speed.

- Lies below 1 and reaches below 0: **the speed does not set the turning.** A gaze on one thing and a curved path are both out as the reason for the even step.
- Lies above 0 and holds 1: **the speed does.** A scan by clicks is out, gaze or curved path stand.
- Lies between 0 and 1 without touching either: a mixture, said as it is. Else undecided.

**Rivals.** (a) An error of the tilt that lasts the whole window is in both halves, so the trust is too high and the slope too low. We will also show the slope for steeper windows (30 and 40 degrees), where this error is small. (b) A whale that brakes in a turn would hide a slope of +1. Then speeds before and after the window should show it.

**Beside it:** the size. A gaze with clicks that wait just for the echo gives a step of at most 2U/c, about 0.12 degrees at 1.55 m/s, where c is the speed of sound.

**Power, before the score** (`results/planted.txt`): 18 tags on 13 dates, 739 windows, median speed 1.55 m/s, scatter within dives 24%, trust 0.92. A true slope of 0 is called "not the speed" in 90% of made-up sets, a true slope of 1 "the speed" in 90%, and neither is ever taken for the other. A slope of 0.5 is called "between" always.

**Second program.** No shared code: pairs of windows of one dive with like tilt, depth and gap, and speeds that differ by 15% or more. Does the nose of the faster one turn faster, and by how much?

---

**Note of 2026-12-23, after the score,** asked for by @YevgeniyMovsesov. The plan took these from T-1894 without saying them.

- **Buzzes and pauses.** A gap below 0.25 s or above 4 s shuts out a window if it *starts* between 20 s before the window and 20 s after its end. Where it ends does not matter.
- **Turning sideways.** Acceleration and compass are smoothed below 0.08 Hz (second-order Butterworth, both ways) and read once a second. The turning is the size of the change of bearing from second to second times the cosine of the tilt, as a mean over the 20 s, then its logarithm. Less smoothing gives larger values.
- **Trust of the speed** is one number for all tags together, from the correlation of the two halves over all windows, each taken with depth, place and tilt out within dives.
- **Files.** The `prh10` files of version 2 of S06, and `prh13` for sw16_134a. Clicks of sw16_134a are those listed as sw16_134ad. Without that swap most of its windows are lost.
- **Signs, added after a second recount.** Up is plus for both. The tilt is the sine of the smoothed nose axis against the horizontal (the x of `Aw` over the length of `Aw`), as a mean over the 21 whole seconds from start to end. The climb is the depth at the start minus the depth at the end, over the seconds between. Speed is climb over sine. No offset is taken out for any tag. A window in which the whale moves against its nose has a negative speed and is left out, not turned round. This is asked of the whole window and of both halves. `results/signs.txt` gives for each tag how many windows are lost at each step.
