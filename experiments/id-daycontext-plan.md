# Does a photographed roster help rank IDN beyond unit and prior frequency?

[PR #2129](https://github.com/DenisSergeevitch/whales2human/pull/2129)
found no selectivity in 2005. Reuse S01 historical rows and S1663B
photographs. Unlike [#1423](id-presence.md) no grouped calls are
provided, [#1663](../theories/current/encounter-gap.md) measured
overlap and [#1645](../theories/current/unit-drift.md) pooled by unit.
[#1982](https://github.com/DenisSergeevitch/whales2human/pull/1982)
predicts unit. Here unit is supplied. Photos may have contributed to
the labels. Test compatibility of field records only, at end of day,
without acoustic attribution, localization or recipient inference.

After inspecting calendar coverage (15 named 2010 dates, seven outside
the S07 map), freeze 2010 as a whole. Training is all earlier years.
Keep codaNUM2018 1..4930, positive integer IDN and nonempty Unit, parse
day/month/year. Count named records including repeated gaps because the
target is the catalogue entry, not a verified sound. Use 2010 dates
with no physical line proposed in s07-join-audit/clip-rows.csv as the
primary panel. This screen does not prove independence from unmapped
recordings. Show all 2010 dates separately. Never update during 2010.

For each provided unit having at least two training names, predict its
most frequent name by training row count. Compare restricting to names
in the S1663B roster that day (Year, Month, Day, positive integer IDN,
Class other than M). Fall back to the full same-unit list if none.
Split ties equally. Score every target, including unseen IDs as misses.
Control with the latest strictly earlier training date of that unit,
using its photo roster as a substitute. Include days with no photos.
Repeat using training frequency counted by distinct dates per ID and
report weighting each test ID equally within each unit-day as a second
sensitivity.

Average hits over rows, then unit-days equally within day, then dates
equally. Show exclusions, changes, retained unseen names, each day and
omissions. Require five or more eligible primary dates, five percentage
points gain over both frequency and historical-photo rules, positive
against frequency on every omission and with both sensitivities.
A shared roster, habituation and selective labeling can mimic success.
No new independent acoustic truth. No tuning.

## 2026-12-23 after scoring

The full panel changed on just one unit-day. Count ambiguous IDN
strings (nonempty, nonzero but not digits), training vs held, multi-unit
numeric IDs and distinct new labels. For each primary or expanded
unit-day show the number of frequency and photo winners. Recheck
unpictured entries against the DateTime column as an alternate calendar.
No reclassification of ambiguous labels or replacement of failed gates.
