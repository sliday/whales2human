# Do tied timing solutions create additional cross-label peak collisions?

The published #2144 clock already counted three partial overlaps and
19 ties on chosen detections. #2147 masked identical pulse windows.
Markrescue measured common raw contexts even without matching anchors.
The new test enumerates every optimal set from markambiguity on both
sides. Retain all 231 labelled clips on their #2144 sample clocks.
Check the chosen anchors and exact raw PCM on overlapping parts.
For each cross-label pair on the same component assess all paired
sets, without pooling incompatible alternatives. Report possible,
chosen and unavoidable collisions by pair at inclusive absolute offsets
0, 1, 5, 22, 44, 88, 176, 441 samples. Also count positive overlaps of
441-frame feature cuts and 1764-frame contexts separately. Record
the union of unique peak pairs, the range of counts for each clip pair,
and date and label concentration. Compare counts over the same component
using a consistent joint choice of sets for all clips in it. Test for
shared maxima within ±44 samples using absolute raw PCM and earliest
tie, independent of the catalog label. A shared context need not share
a maximum, and neither observation resolves source identity.
