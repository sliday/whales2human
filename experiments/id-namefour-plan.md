# Local support audit for two named series on fixed seconds

Exploratory after #2144. #2173 tests catalogue assignment on selected
seven-mark groups. #2175 searched those bounded intervals with the
number of marks supplied. #1519 used paired marks on a shared clock.
Here ask whether full component seconds can even support #2291 and
#2293 at one total peak per second in aggregate within each component.
No name predictions, no cross-component slot borrowing, and no
biological source or device-wearer inference.

## Coverage before audio scoring

Use all 173 #2144 components represented by 231 labelled mono crops.
On the #2144 common clock take the earliest labelled crop origin
as zero and union the labelled PCM, requiring byte agreement on
intersections. Keep every nonoverlapping half-open full 44100-frame
second from zero that has complete coverage. Disclose gaps and
partial tails. Verify every [-88,353) mark window and global duplicate
class. Catalogue labels and dates come from id-pooledlag-features.
Exclude all occurrences of repeated window classes, and marks within
441 frames inclusive of any other annotated mark in the component,
including across second boundaries. Count the less strict exclusion
of repeated windows only as an upper comparison. Keep clipped audio
for coverage. Require exactly two original names represented in the
second before any exclusions and at least two surviving marks per
name. Record previous-day availability for each name using the full
231-crop reference table, plus a sensitivity excluding references
with repeated anchors. Earlier means strictly earlier calendar date.

Report by day, component and pair. Count the denominator with
four or more complete component seconds as a necessary condition
to receive four slots under the frozen per-component rule. Require
at least ten eligible seconds across two days with that quota and
both names previously available before planning a scored transfer.
This is a minimal local diagnostic threshold. Smaller support
ends the analysis at coverage, without any peak search.
