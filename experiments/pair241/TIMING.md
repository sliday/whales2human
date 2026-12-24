# Timing stress test — secondary, post-score

Already seen: 58 close out of 119 paired positions with both flags, the primary profile
pass and forecast failure. Do not change them. Ask whether the *number* of near-depth
co-marked positions requires minute-scale coordination after fixing the hunting layer.
Use the same kept segments and grid (nearest, nominal displacement not zero).
Report each animal's median marked-minute midpoint, number of marks and close/total
paired marks by segment. Compare the closest start-time alignment to all combinations;
these are different denominators. Do not time-order buzzes inside the bins.

Keep one tag intact. For the other tag, within each run, fix number of flagged minutes
in each 100 m depth band (floor of midpoint/100). Independently choose positions
uniformly inside each band. Repeat with tags reversed, then also partition each band
by the same movement class as PLAN. Count all co-marked positions and those also
within 100 m. Compute exact reference distributions by adding hypergeometrics across
cells via convolution. Report expected counts, discrete 2.5/97.5% quantiles and inclusive
upper tails, movable positions, and means of observed minus expected close counts per
minute weighted equally by run. Repeat shifting b +/-20s. Report pre-first-exposure
subset for the nominal clock. Check depth-only count expectations by direct counting.
Require at least 25% movable minutes in each direction and upper tail <=.05 in both
directions for both partitions and all clocks for a robust excess, otherwise report
lack of support or fragility. These tails describe a chosen shuffle, not inference:
minute sequence/serial dependence is broken. This control targets timing, not shared
prey or reception. A real interaction might influence both the tracks and the margins.
