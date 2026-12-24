# T-2590 · One moving direct path fails all 105 selected histories at 10 m/s and 1 ms tolerance

[#2590](https://github.com/DenisSergeevitch/whales2human/pull/2590) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/one-moving-path/plan.md) · [Output](../../experiments/one-moving-path/out.txt)

**All 105 selected histories failed as one direct path. All 105 original splits and 2 last-click swaps survived a necessary speed check.**

We tested a constant propagation speed of 1,469 m/s with stationary receivers, a 10 m/s source speed cap and ±1 ms per marked arrival. These are scenario assumptions. The arrival interval at a fixed receiver is the emission interval plus the change in range divided by sound speed. A path moving at most v changes range by at most v times the emission interval. Intersecting those three receiver constraints gives the lower bound in the [plan](https://github.com/eugeneasib/whales2human/blob/db174b6ddb2b4aa13a77ef6bbb92ddb305fe1aed/experiments/one-moving-path/plan.md). Unknown fixed clock offsets cancel. Clock drift and switching propagation paths need separate checks.

The smallest joint lower bound was 23.43 m/s (line 31), already over the stress cap of 20. For the original split even the largest lower bound was only 0.421 m/s. This is a lower bound, not a speed estimate. A necessary condition can pass with no realizable trajectory. Each pair is allowed its own timing errors. Two last-click exchanges still fit (lines 62 and 96). Splitting survives every date deletion across ten files on nine dates. At ±3 ms and 10 m/s, two joined histories and 14 exchanges survive. At ±3 ms and 20 m/s six joined histories survive.

**Selection matters.** [#834](https://github.com/DenisSergeevitch/whales2human/pull/834) chose stable tracks already separated by at least 12 ms on one delay. The swap check is correspondingly easy. The 105 rows share marks, files and dates. This is a physical consistency audit of preselected paths, not evidence of general classification accuracy. One animal with direct and reflected paths, mismatched pulses, and multiple animals remain possible.

## Reproduce

Rychen et al., ETH Zurich [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), CC BY 4.0. Reused @Waland2's derived #834 arrival marks on fixed A1–A3 (50 kHz) with no new picks.

Python 3.10+ standard library from the project root. The SHA-256 of the measurement file is verified.

```sh
python3 -I experiments/one-moving-path/test.py experiments/path-profile-marks.jsonl
```

[Analysis](../../experiments/one-moving-path/test.py) · A second agent used integer interval intersections for emission times in both chronological directions. All 12 sensitivity combinations agreed, including the two surviving exchanges.

**Next test.** Test consecutive unselected arrivals including labeled one-source echoes and independent clock calibration. No change to Hear or to the discovery table.
