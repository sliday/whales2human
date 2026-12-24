# Can early spectral ranking resolve ambiguous inter-array lags?

Offline BLE AMAR analysis. [#1615](id-crossmono.md) searched with
one grouped stream and [#1622](id-peakquality.md) filtered peaks.
[Oneanchor](id-oneanchor.md) combined local spectral matching with
early seed timing. #2216 ranked synchronous ungrouped peaks given
a fixed earlier timing solution, including evidence of similarity at
a displaced lag. Here rank competing early lags on two ungrouped
receivers and check later coincidences using times alone. No claim
of clock truth, biological clicks, source attribution or live use.

Reuse #2216 timing settings, channel 2, #1622 peak descriptors and
#1600 coarse correction (-51 s). Retain eight strongest peaks per
file second. For each of nine 20 s blocks per file pair take A
[2,7) and B [0,10) and count #1615 repeat votes (±2.5 ms, ±2 s
integer ms grid). Skip maxima below eight. Take the greatest count
then nearest zero then smaller lag. Select further candidates in
the same order, excluding ±20 ms of each selection, stopping below
the maximum minus one vote. Primary sample has two or more candidates.
The 14 transfer pairs already show 46 ambiguous blocks on six dates,
18 exact ties and 28 one-vote margins. The other 79 supported blocks
keep their original choice. Report the six timing-screen pairs and
46 [automatic-only interior pairs](id-lagtag-interior.csv) separately.
The latter cover four different dates and use identical settings.

All methods predict once per ambiguous block. Baseline uses the
first lag. For each candidate take all early pairs within 2.5 ms.
Average the fraction of alternative paired B peaks farther from A
than the corresponding B peak, half ties. Choose largest mean using
#2216 Euclidean 12-band shape, separately absolute relative-level
difference. Break ties in original candidate order. No late features
or marks in the ranking. The peak extractor itself uses offline
full-file filtering. As a comparator also average uniformly across
candidate lags. Never drop a block for weak late support.

Evaluate each lag on A [12.51,17.49) within 5 ms on B, separately
also with ±500 ms displacements. Score matched fraction minus mean
of displaced fractions, keeping zeros (including empty query blocks).
Average blocks within file, files within date and dates equally.
Show raw fractions, coverage, lag changes, wins and losses, exact
ties vs one-vote deficit, all supported blocks, dates and omissions.
Report also ±100 ms in place of ±500 ms as a periodicity check.
Require at least 20 ambiguous blocks on four dates, a gain of two
percentage points over timing on the primary adjusted score, a
positive gain over timing and level on every date omission, and
positive raw and ±100 ms adjusted gains over timing. Apply the same
criteria separately to interior. Do not combine panels or tune if
unsupported. Shared periodic signals could survive wrong lags.
