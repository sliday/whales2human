# Matching historical contexts leaves one indispensable reference date

[Plan](id-namecalendar-plan.md) · [Per-query support and decisions](id-namecalendar-decisions.csv) · [Omissions and transitions](id-namecalendar-summary.csv)

Post hoc supplement to namecurve. Every available scalar lag decision
survived both restrictions. **Removing January 23 from the gallery
leaves only four of 18 shared-date queries and one of 14 shared-PCM
queries.** This limits any inference that the ordering generalizes
across recording contexts.

Use the same supplied query groups and names, excluding earlier
gallery clips that contain repeated anchor windows. Shared dates
require both names on each retained prior date, with equal date
weight. Shared PCM requires both names in the same earlier connected
components, equally weighted across components. Take medians at
each level for scalar lag and arithmetic means for each normalized
curve coordinate. No future day enters.

|Query day, 2005|Pair|Seconds|Shared dates|Shared PCM components|
|---|---|---:|---|---:|
|Feb 2|5130 / 5561|2|None|0|
|Feb 3|5560 / 5561|13|Jan 23|7|
|Feb 3|5560 / 5727|1|Jan 23|0|
|Feb 7|5560 / 5727|3|Jan 23 and Feb 3|0|
|Feb 17|5560 / 5561|1|Jan 23 and Feb 3|14|

## Matched outcomes

Compare to all earlier references only on supported seconds. Lag
entries are strict correct / tied / reversed, identical before and
after each restriction. Curve columns are strict successes with no
ties. The restricted date set covers 16 query components and the
restricted PCM set covers 13.

|Centers|Restriction|Seconds|Lag|Full curve correct|Restricted curve correct|Changed curve orders|
|---|---|---:|---|---:|---:|---:|
|Original|Dates|18|12 / 6 / 0|12|9|3|
|Refined|Dates|18|12 / 5 / 1|13|8|5|
|Original|PCM|14|8 / 6 / 0|8|8|2|
|Refined|PCM|14|8 / 5 / 1|9|7|2|

The PCM rows contain only 5560/5561. For this pair the shared-date
curve fell to 5/14 and 4/14, respectively. All four other supported
cases stayed correct by both methods. Weighting components equally
on shared dates, original lag earned 82.8% with half ties against
50% for the curve, refined lag 79.7% against 43.8%. Under shared
PCM the corresponding scores were 78.8% versus 61.5% and 75%
versus 53.8%.

## Omission sensitivity

Gallery omissions compare the restricted rule with itself before
and after deleting one date for queries strictly later than it.
Omitting January 23 removes 14 shared-date and 13 shared-PCM cases.
Among the four surviving shared-date cases one curve order changes
at each centering. The single surviving PCM reference comparison
does not change. No other single gallery date deletion changes
support or decisions under either restriction.

Query-date omissions hold the galleries fixed. Removing February 3
leaves four shared-date cases, only one of them with shared PCM.
The curve scores 4/4 versus lag credit 3.5/4 there. The contrast is
sensitive to a single date. Shared recordings can retain common
channel or path effects. Neither supplied label nor component
membership establishes physical source.

## Replay

Same Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips)
and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) inputs
as namecurve. Use its pinned downloads in the same shell and its
saved decisions in experiments. Python 3.11.6 with NumPy 2.3.5.

```sh
m="$d/id-namecenter-marks.csv"
python -IB experiments/id_namecalendar.py INPUT "$a" "$q" "$m" experiments/id-namecurve-decisions.csv
python -IB experiments/id_namecalendar_check.py INPUT "$a" "$q" "$m"
git diff --exit-code -- experiments/id-namecalendar-*.csv
```

All 40 original and refined baseline margins were reproduced. An
independent check uses full correlation, explicit per-clip weights
and a dot product for the difference between squared costs. It
verified all 618 rows including unsupported comparisons.
