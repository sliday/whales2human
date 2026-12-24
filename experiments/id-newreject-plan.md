# Does raw shape distance support rejection without a unit?

Post hoc follow-up for @alitsvin after newglobal 4306542f5 (raw
.672, relative .572 by date on mixed pairs). Offerglobal tested
fixed radii and deletion stability. Offermargin calibrated a quota
on local survivors. Calfshadow used a newcomer extreme in S24G,
and id-unknown removed callers. This tests rolling medians of
observed returns in a global S01 gallery.

Keep newglobal's 2,676 named calls, day/gap duplicate exclusion,
supplied type and count, normalized interval vectors and equal
weight past daily centroids for each ID. No unit in prediction.
Require at least two past templates, unique nearest (1e-12)
and positive half nearest rival separation. Score raw Euclidean
distance and distance divided by that half separation. Within each
type/count use only scores recorded out of time on earlier dates
for calls then already enrolled, including errors and refusals.
At least two such dates required. For each score offer nearest
if at most the median of those past calls. Freeze each day before
adding its calls. No fallback or threshold search.

Compare with original #2333 (relative below one) on all calls
and common calibrated support. Also show intersection with #2333
to distinguish extra refusals from relaxing its gate. Count hits,
errors on returns, first raw S01 dates, previously seen names
missing this template, abstentions, coverage and precision. Average
coverage, hits/query and errors/query equally over query dates,
precision on issuing dates only. Separate before 2011 and after
2010 and list days and IDs. Fewer errors together with maintained
hits would dominate. Otherwise quantify the tradeoff. Archive
labels are assumed available after each date.

Run `python3 -IB experiments/id_newreject.py ../inputs`.
