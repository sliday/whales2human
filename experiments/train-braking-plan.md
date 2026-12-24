# Does tightening sonar predict less vertical travel?

@loglapa with Codex · 2026-12-22 · exploratory, one encounter

Closest [#1372](../theories/failed/sonar-clearance.md) and [#1573](https://github.com/DenisSergeevitch/whales2human/pull/1573) concern clearance and relabelling on these same 29–30 August 2019 Norwegian 241a/b records, whereas **less next-minute travel specifically after shortening shared intervals**, beating both prior travel and a displaced pace label, would distinguish braking from simply continuing the dive. [#1582](../theories/failed/buzz-spacing-motion.md) used buzz minutes without arrivals. Faster sampling by a searching whale might mark local prey worth lingering near. Shared dive phase or beam orientation could produce the same association.

Read prior findings, methods, public titles, metadata and digest only. Bind both tags and every overlapping product including S300T across midnight. No other dates, partial dates, training, reservation or independent test. Use [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) exactly as [pinned](pressure-time.sha256), all conditions. Assume attachment through each minute series. Replay with Python 3.12, numpy and rdata via
`python3 -I experiments/train_braking.py ROOT` with the two pinned paths under ROOT.

## Freeze at each minute

Use [#505 reader](pressure_time.py), finite sss and z, unique sorted elapsed seconds, sorted finite mtab.depth_first at datetime UTC. Origins 30765.4 and 34995.4 seconds from Aug 29 UTC midnight. Repeat [#1372](sonar_clearance.py) matching at each observed minute start of either potential B, using only clicks through 10 s before issue. On a's scale add 4230 to b. Join consecutive five-click windows when b starts in [a−3,a+3), each a gap >0.2 s and four corresponding gaps differ by <0.002 s each. Sort unique (a time, b minus a) pairs lexicographically. Append to most recently created compatible chain (a step ≤60 s and absolute lag step <0.020 s), else start one. Take first 12 pairs of chains reaching 12. Require strictly increasing times on both. Process first appearance per B by first pair, never retry that start on that B.

Use [#1338](../theories/current/click-maker.md) start only. On each list take absolute natural log of preceding gap divided by median next three consecutive gaps at first pair. Require <0.1 on provisional A and >0.2 on B, abstain if unavailable. Require all 12 earlier on A under nominal join. Count clock-robust subset separately requiring same sign even for ±(1 s + 50 ppm times elapsed b seconds) relative error per pair. Also rerun with b origin ±1 s including matching and issue, and count completed chains with b displaced ±60 s. Neither criterion excludes third animals or echoes. Without independent wearer and direct-path checks abstain on verified identity and response order. Score provisional forecasts regardless.

Shortening means median last three B gaps of 11 strictly below median first three, ties go with other. Use first eligible chain per B minute. Require B depth >20 m at issue (dive = maximal consecutive >20 m minute run, including truncated runs), consecutive B history through three minutes before last B grid point strictly before earlier first mark and from there through issue. Record missing exact +60 s separately, never replace.

## Test

For absolute depth change over next minute predict previous minute's absolute change v. Predict 0.75v on shortening, v otherwise (modest proportional braking). Score mean absolute error reduction in metres across issues. Require ≥1 m, positive after removing any single B dive, and strictly better than each control. Require both classes and ≥2 dives, else inconclusive. Controls use same baseline gain definition. Brake on every issue, rotate shortening one issue forward cyclically within each B in time order, and apply original rule to minute ending at last B point strictly before first mark using preceding minute as history. Report by direction, all misses, and compare against two-minute mean prior travel as additional challenge. No inference across dates. Recompute decisions with future marks removed and check errors independently. A timing or identity failure limits even a win to a list association. Next test needs new synchronized pairs with wearer-specific waveform evidence.

### Tie and scoring conventions before the first run

Include a full five-click match only once both fifth clicks are available
by the cutoff. Add all five pairs. Order chains by first pair. B's 11
gaps are between consecutive paired marks in the prefix. A dive is local
to one B tag and breaks on a missing minute. Pool issues equally and
count a miss when the proposed absolute error strictly exceeds the
persistence error. The extra two-minute benchmark averages the last
two absolute minute changes. The shifted clock checks keep pressure
timestamps fixed. No control changes the primary case list.
