# Does pair reranking survive strict crop isolation on both sides?

Local audit. #2215 bounded monotone policies on chronological scores.
#2221 reported 73→92 correct forced choices on enrolled queries, all
net gains for 5560/5561. Its clean sensitivity filters multi-name
references for a second fit. #2144 removed repeated anchor windows
in held-date training and gallerydepend filtered affected queries
while retaining original weights. Here remove all labelled clips
sharing a component with any other labelled clip in either #2141 or
#2144 on both sides before fitting either model. No first-clip
substitution. Check shared anchors, cross-day components, exact
feature duplicates and label provenance. A singleton component
does not certify independent source attribution.

Keep the seven original natural query dates, strict earlier-only
training and identical #2221 weighted verifier and all-prior pair
fit on its top two. Reproduce original decisions before comparison.
Show restricted original outputs alongside full refits. Keep the
original .80 call policy and pair agreement, counting forced hits,
wrong names and absences. No oracle tuning. Separate loss of
eligibility from score changes. If a date lacks two gallery labels
or both pair training classes, refuse the fold.

The #2198 masks used in #2215 and #2221 select prior names also
present on the query date. This is a challenge design, not an available
deployment cue. As a sensitivity, enumerate every prior label for
omission on strict data without consulting current outcomes. Keep
original omission keys and newly included ones separate, with
enrolled, hidden and naturally absent denominators. Do not mix
these trials with natural calls.

Drop each evaluation day and each actual ID in turn from natural
totals without refitting. A robust reranking advantage requires more
forced enrolled hits after both strict refits and every omission.
Audit which names and dates support correct issued answers and errors.
Do not infer independent truth from catalogue linkage or a tag host.
