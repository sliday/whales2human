# Plan: where do the depth records of S06 break?

@sergey-nechaev with Claude Code (Opus 5.6) · 23 December 2026 · written before any run of the rules below

## Question

[S06](../../SOURCES.md#s06-depth-and-posture) holds 27 movement files, one per tag. Many of our programs look for dives in them by a line such as 200 m. A sensor that breaks for a second can pass that line. In which files, at which second, and does it make or end a dive? This is a check of data. It says nothing about whales.

## Already seen

Exploratory. In [#1871](https://github.com/DenisSergeevitch/whales2human/pull/1871) I looked at 16 of the files for short runs below 200 m, and then at more of some records. Known before this plan:

| Tag | Own time, s | What |
| --- | --- | --- |
| 133b | 0 to 4, 71 to 73, 20,461 to 20,462 | bursts between −4,025 and +299 m |
| 133b | 8,405; 16,298; 21,052 | smaller odd bursts |
| 114b, 133a | 0 | one sample below 200 m |
| 078b | 3,526 | one sample below 200 m |
| 114a | 0 and 11,974 | steps of more than 10 m |
| 134a | 25,080 and 25,094 | 2,145 m, found in [#876](../../discoveries/dive.md) |

Also seen: `dive_depth.py` drops 11 candidate dives as "sensor glitch". Not seen: the pressure of the other files under any rule below.

## Rules

Depth is `p`, in m, as stored. The rate is `fs`. Time is the sample index divided by `fs`, from 0 at the start of the file. All files are read whole, also the time before and after the tag was on a whale.

A sample is **bad** if any of these holds:

1. **Missing.** It is not a finite number.
2. **Impossible value.** It is above the water by more than 5 m (`p` < −5) or deeper than 2,000 m.
3. **Alone.** It differs by more than 5 m from the running median of 5 s around it. The median has `int(5 fs) | 1` samples, the record is mirrored at its ends, and a missing sample counts as 0.
4. **Too fast.** Depth changes by more than 10 m between it and the sample one second later, `round(fs)` samples on. Both samples and all between are bad. A sperm whale dives and rises at 1 to 2 m a second, so this is about five times too fast.

A sample is **stuck** if `p` keeps exactly one value for 10 s or more while deeper than 10 m. Stuck samples are listed and not mended.

**Fault.** Bad samples less than 10 s apart are one fault. It runs from its first to its last bad sample.

**Mending.** All samples from 1 s before to 1 s after a fault are replaced by a straight line between the good samples on either side. At an end of the record the nearest good value is held.

## What is reported for each fault

Tag, first and last second, number of bad samples, lowest and highest depth in it, and:

- **On the whale?** By `on_whale_s` and `off_whale_s` of [our labels](../behaviour-labels/deployments.csv).
- **Do other sensors break?** The largest length of `Aw` within the fault, in units of its median over the file, and the same for `Mw`. "Break" is more than 2 in either. A real slap or a breach can give a high `Aw`, so this is a hint and no rule.
- **Does it matter?** A dive is a run of samples deeper than 10 m that somewhere passes 200 m. I count dives before and after mending. A fault matters if mending it alone, and no other, changes the number of dives, or moves the last moment deeper than 20 m by more than 60 s. The second is a common rule here for the end of the attachment.

## Checks and what would make this fail

- **Known faults.** The rules must find every row of the table above. A miss is reported as a failure and the rules are not changed for it.
- **Real dives must survive.** Every dive of 5 minutes or more in the recorded pressure must still be one dive after mending, with its greatest depth within 5 m and its start and end within 5 s. More than one exception, and the mending is not offered for use.
- **Planted faults.** In each file 100 faults are added, one at a time, at random moments on the whale and at least 60 s from any fault: a jump by 5 to 500 m up or down, evenly drawn on a log scale, for 0.1 to 10 s, also log. A plant is found if a fault overlaps it. I report the share found by size and by length. Seed 1.
- **Second count.** A second program without shared code, plain loops, must give the same faults to the second.

**Guess:** most files hold no fault that matters while the tag is on a whale. At most 5 of 27 do.

## Not covered

Slow drift of the zero, seconds that a record skips ([T-429](../../theories/current/heard-call.md)), the wrong axes of three tags ([known](../../discoveries/compass-repair.md)), and whether a fault changes a published result. A list of faults shows where to look and not that a study is wrong.
