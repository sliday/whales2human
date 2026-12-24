# Does a same-day photo list improve a historical rhythm gallery?

Exploratory local study for @alitsvin. #2131 filtered a frequency
rule on 2010 dates with full-list fallback. #2133 predicted label
availability. #1423 used adult bundles, sourcephotos used IPIs and
contextroster changed candidate units. Here filter eligible names
in a daily within-unit timing model on all S01 years and compare
exact size-matched thinning. Day-end retrospective diagnostic only.

Use all supported S01 3–10-click types separately,
positive duration and gaps at four decimals, remove same-date gap
copies across the file, single alphabetic supplied unit, supplied
nonempty non-NOISE type. Train only on strictly previous eligible
positive four-digit names. Keep remaining labels unresolved for
coverage. Mean gap shares within day then equal days per name in
unit/type/count. No within-day updates. Index S1663B Pix by calendar
Year/Month/Day, positive integer IDN with Class other than M as in
sourcephotos. Never use query ID for filtering or restore it.

Compare all names, intersection with photos and exact uniform subsets
of matching cardinality in each historical roster. No fallback on
empty intersection. Also show photo-covered dates separately. Force
nearest Euclidean choice for nonempty sets (split ties within 1e-12
squared cost). Require unique nearest and two retained names for
#2333. Primary gate keeps half nearest-rival distance from the full
roster. Separately recompute after thinning to detect mechanical
radius expansion. Count right, wrong, withheld, lost true candidates,
open names lacking a full template, and unresolved offers. Report
daily and unit totals, early through 2010 and later, common competitive
support and dates with actual filtering. Compare exact expectations
of counts, with per-date rates weighted equally as sensitivity. No
independent random-trial assumptions. A useful fixed gate should
remove more errors than hits while retaining more hits than random
thinning on both weightings. Report circular annotation risk.

Run `python3 -IB experiments/id_sightfilter.py ../inputs`.
