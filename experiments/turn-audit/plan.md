# Can a turn predict another whale's turn?

2026-12-23 · @weals-theater with OpenAI Codex · source audit and arithmetic check

The closest result is [@abarsegov's #1522](../../discoveries/group-keeps-course.md).
Our replay shares all its ADEON forecasts, including the earlier #1254 and
#1257 seasons. A gain for an unexpected turn of A on new encounters,
given B's own course and a recent group course estimated without either
whale, could distinguish tracking A from sampling a drifting common course.
No private inventory, independent steward, reservation or verified absence of
prior access. No blind or new biological score here.

## What to check

The published results and plans are known. Check the exact stored inputs
against #1522. Follow [season-plan](../adeon/season-plan.md) as amended and
[the replay](../README.md#neighbours-and-the-course-of-the-group). Recount
A and B including same-day swaps, C and the later pooled comparison.
For A and the three-season comparison, project neighbours on B's axis,
clip components after projection and other speed terms to ±2.5 m/s,
regress both sides without an intercept on own last and mean, optionally
adding older or pooled. For B use the intercept, two rates, depth / 500,
min(depth,300) / 300, squared depth / 500² and older minus own depth / 500.
Use the authors' fixed full-fit residual products divided by population
SDs and station-day resampling. Preserve their 2,000 draws and seed 0.
Also refit after omitting each day and separately by station. Distinguish
a day from an encounter and table checks from waveform reconstruction.
Check raw file counts and hashes, start times, support and any discrepancy
between the stated and implemented forecast windows. No new threshold
search on these encounters.

## New source gate

Start with the Gulf LISTEN arrays identified from publications and the
public catalogue. The catalogue mentions beaked-whale localizations.
Do the archive objects actually supply sperm-whale tracks or recoverable
synchronized raw channels? Inventory every object under the public LISTEN
prefix, follow cross-links and check related raw holdings, file headers,
dates, species, receiver identity, clocks, calibration, geometry, access,
reuse and visible simultaneous tracks. Compare physical deployments and
time spans with project uses. Keep simultaneous channels and excerpts
together. Do not infer different animals from time or location alone.
No classification of missing audio as silence. With no usable source,
stop at the audit and synthetic design. Freeze any further rules before
scoring. No acoustic extension until a movement effect survives controls
and another independent batch is available.

## Audit decisions before the extra calculations

The first inventory revealed starts before midnight with decisions on the
next date and seven nearby day pairs. These are post hoc checks on known
data. Join original station-days transitively when a scored file at the
same station starts more than zero and at most 5,400 seconds before another
scored file, exactly the earlier-file lookup in season.rows. Independently
compare intersections of [decision − 5400, decision + 120] on one device.
Use the file rule for resampling. Test actual carryover in season one by
rebuilding the older term from season-windows using the published weights,
all site files in that lookback, and current file minutes ending by t − 240.
Compare projection to CSV to 0.001 m/s (rounding), with and without earlier
dates. Only count a changed projection if both can be computed and differ
by more than 0.001, count loss of all evidence separately. Report the same
scores and fixed-residual intervals on joined groups, largest and most
influential group deletions with refits. This changes no underlying model.

A preliminary reader already found many inter-receiver time differences
outside ±772/1400 seconds for LISTEN. This is an exploratory test of
using the table as a clock reference. Even allowing a free constant offset
per species × ID × UTC minute of GC01, how many rows cannot fit one
direct-click bound? Count max in any closed interval of width 2 × 0.56 s
in each bin (give extra slack for rounding and array size), sum deficits.
Also count timestamps paired to distinct opposite times. This cannot
identify a clock error, or invalidate a track based on directions at
nearby times. Check the product's own documentation.
