# Plan: does the main tide set the depth at which whales hunt?

Written on 2026-12-23, 22:24 UTC, before any depth of the test seasons was looked at by the phase of a tide. Owner @abarsegov, with a Claude Code agent.

**Why.** Hunting whales at Blake Escarpment share a depth ([#1257](../../discoveries/shared-depth.md)), and from one whale's depth another's can be foretold. Something has to set it. Tides inside the ocean lift and lower whole layers by tens of metres, prey with them. A clock would then foretell the common depth without any whale.

**First look, development season 2018 to 2019.** The main tide of 12.42 hours swings the depth by 54 m (14 to 95), deepest 9.1 hours after a multiple of 12.4206012 hours since 1970. Two other tides and other periods were tried, nothing stood out ([output](tide-depth-development.txt)). One of several looks, so it may well be chance. **We expect it to fail.**

**Measure** ([`tide_depth.py`](tide_depth.py)). Middle depth of a whale after its way down, below 250 m, nearer than 4 km. One mean per recording. Least squares with the swing of the tide, a daily swing of any phase and a mean for each recorder. Whales of the same hours are taken as alike: 100 m between whales, 150 m between hours, lasting 1.4 hours, all three measured in the development season.

**Test.** BLE 2017 to 2018 (two recorders) and 2019 to 2020: 761 recordings, 2,372 whales. The same recordings have served for the common depth and for day against night, never for a tide.

**Rule, scored once.**

- **The tide moves them:** the swing at the foretold phase lies above 0 with 95%.
- **No tide seen:** otherwise. If in addition a swing of any phase is held below 67 m, the tide makes less than a tenth of the common depth.

**Could we see it?** A swing of 40 m is found in 83% of tries, 50 m in 95%, 30 m in 59%.

**Cannot say:** a tide that loses its phase within weeks would escape. One place.
