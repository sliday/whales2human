# Challenges after the first score · 23 December 2026

At the mark 4/12 winning frames had sufficient signal. Eight louder B
frames were outside the accepted level range. A partial frame can pass
and later fail the upper bound. Recount all 12 by independent integer
PCM decoding, given only tick and all above-threshold j indices. Keep
the original score. Reopen **all** (j, k) opportunities through the
cut, including the incomplete frame, for b−2 ms and b itself. Report
earliest threshold crossing within each original winning frame relative
to b. Use the same strict sample convention as in the plan. Count any
A mark within 2 ms of this crossing. The mark could be inside a transient.

Four peaks passed the B recurrence screen, two about 6.3 ms after b.
To challenge specificity, move the same template and exact lag to the
nearest other B row in the same file (absolute opening gap, earlier
opening on ties, at least three clicks, omit its first click). Apply
the identical median and shifted controls, no refit. This tests whether
a repeat follows B marks more generally. It cannot establish an echo
or a particular individual. Also record whether the winning j frame
actually contains a listed A opening.

## After the rescan

The integer checker initially crashed by passing a raw step to a power
comparison. Corrected before using its output. It then agreed, but one
crossing appeared as −0.0000 ms and another frame passed before b at
171.4 s. Also report nearest-sample b (ties even, exclude that sample)
for the original frame and rescan. For every successful exact rescan
inspect when that frame first qualifies. Do the **last 60 differences
strictly before b** recur before later B marks? Use the same normalized
dot product, allow the template to end 0–120 samples earlier than the
last sample before each later mark. Compare with the larger median
when ending another 360 or 720 samples earlier. No B or later samples
in any template or search segment relative to its own mark. Same .6
and .1 criteria. Also report signed distance to the nearest listed A
second click from the band relative to b, absent if none. This is
post hoc, to distinguish a repeated onset before the label from
evidence of an A continuation.
