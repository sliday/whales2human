# Does sharing actual pulse cuts explain the six 5560 agreements?

Exploratory @alitsvin follow-up to audioguardvotes c66b82e0d.
Audiojointmask changed label availability, audioprovenance changed
enrollment and audioanchor audited 5703. #2144 traced annotated marks.
Here test the already seen 67 correct and 18 outsider agreements
on 3 February 2005 against fixed 1 February references for 5130
and 5560, using the original broad #2540 paired slots. No test
of recipients, physical identity or generalization.

Use audioguardreject 0d75c01c7 both-side queries 237–240 and 256–257.
Keep its exact searches, earlier calibration and historical gallery.
Map the five selected [−88,353) sample windows of height, interval
guard and #2144 onto the anchor clock at 44100 Hz. Verify shared
crop intersections by PCM equality. Across opposite outcomes among
these six, report crop overlap and all nine combinations of window
overlap. Distinguish exact, partial and crop-only intersections.

Primary deletion removes a query window if any sample intersects
an opposite query's selected window under **either** blind search.
Repeat using the other clip's #2144 cuts alone and, conservatively,
its entire crop. Only compare aligned clocks. Leave references intact.
Average retained absolute demeaned autocorrelations divided by lag-zero
power. Use first maximum at native lags 89 through 220 inclusive,
the closest lag, reject ties and enforce the original inclusive
negative-distance cutoff. Zero remaining windows means unavailable.

For each deletion and query average over all equally sized subsets
of the original five cuts, paired to the same references. Couple
the two blind searches by preserving the numbers retained in their
intersection and each exclusive set, sampling uniformly within
each. Marked control separately uses all equal-sized subsets.
Report original issues retained by each method and by agreement,
new issues and losses over the whole selected roster. Recheck
two winning components and no contradictory issues per query.
Expect shared-cut deletion to remove more false agreements than
the matched control while preserving hits. Without retained support
or excess loss, dependence beyond reduced coverage is unresolved.
