# Does recent change help forecast the sound field?

@mussolene, 2026-12-23. Exploratory methods study related to [T02](../theories/current/shared-rhythm.md).
All four dates and both grids have been explored. This freezes a replay and
one additional sensitivity check before running that check. No fresh holdout.

Start from the [18 selected BLE files](phase-history.sha256) in SADEON.
Work separately within each file. Include quiet and noisy intervals.
Do not use annotations. Predict the phase of band energy four seconds ahead.
The baseline knows six complex coefficients and their unit vectors at time t.
Give the challenger the same information at t minus 100 ms as well.
Both forecasts are available at t. Both already use seconds of history.

Use causal 3 to 24.5 kHz filtering and 1 ms log power. Project the last two
periods onto each sinusoid. Periods in milliseconds are A (233, 487, 1061,
1879, 4211, 7481) and B (277, 557, 919, 2221, 3761, 8291). Step 100 ms,
leave 17 seconds at either end. Fit standardized ridge (0.1, equal date
weights) on three UTC dates to predict unit vectors on the fourth. Rotate
through all dates. Average squared shortest angular errors over origins and
coordinates within date, then over dates, then take the square root.

The prior comparison favored history on targets with disjoint input and
target windows (first four A, first three B). For the new check score only
the first three on both grids, retaining all six inputs. Require lower error
on each date on both grids for a consistent direction. Any tie or reversal
counts against that pattern. Also report all six (overlap), 200 and 300 ms
histories, train mean, simple phase advance and recent power alone. No
selection among these alternatives. Earlier 2, 8 and 17 second horizons are
outside this replay. Serial dependence, filter memory and mixtures could
explain gains. A behavioral or communication claim needs separate data.
