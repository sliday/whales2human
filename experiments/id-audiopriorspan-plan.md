# Does an earlier duration median replace the privileged search width?

Exploratory @alitsvin check after audioblindspan 46693554c. Its
endpoint oracle and a centered window with true span width selected
the same peaks. Blindpadding tested catalogue margins, audioblindpulse
used full pre-cut files. Here use no target-specific width and test
dependence on centering with every equal-width position.

Freeze the [same search, guard, 43 queries, 12 unmixed queries,
references, coverage and weights](id-audiopriorspan-parent.md).
Use the median S01 Duration in seconds over strictly earlier dates
among the 231 linked 2005 clips passing audioscreen d85428cce,
with CodaType 1+1+3 and five annotated clicks. Count each eligible
clip once, include all historical names and use no test-day labels
or marks. Convert the median to samples by multiplying by 44,100
and rounding halves upward. Add 1,103 samples on each side and
one sample for inclusive endpoints. Withhold if no history or
window wider than file. Compare the centered start floor((length
minus width)/2) with uniform integer start 0 through length minus
width inclusive. Enumerate exactly by partitioning starts at
candidate inclusion boundaries. Verify results against direct
search at selected starts. No fitted shift or target duration.

Compare prior center, prior random position, original whole file
and original oracle. Keep all trials and count unavailable as no
success. Compute exact fractions of starts containing both first
and last target centers and matching within 88 samples, mean number
of recovered marks and complete recovery. Report absolute offset
from target midpoint to file midpoint, and separately how closely
clip length follows the supplied S01 duration plus one second
(within one sample). These are retrospective diagnostics only.
Report date results and date omissions. Require prior center to
beat whole and random in recovered marks and both acoustic scores
under each supported omission for stable gain. The random placement
control is restricted to curated clips. No continuous detector or
biological source inference.
