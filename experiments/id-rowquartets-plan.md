# External worksheet-row challenge to the balanced lag split

Local exploratory supplement after namesupport. #1472 started from
supplied interleaved rows. #2186 selected seven-mark groups from
alternative searches. #2290 allocated extra peaks. Fourreject
grouped by height only on a globally restricted quota and namejoint
had supplied candidate labels. Here apply the frozen namesupport
criterion to all first-four peaks on S04 and Remote, including
unmarked seconds. Prior results on these recordings are known.
The reference is worksheet row membership only.

## Coverage before evaluation

Replay all 7414 complete one-second grid cells on channel one from
#2290, 60 or 96 kHz. Reflect missing filter context at file edges.
Use 20 ms real context where possible, 3–20 kHz fourth-order
Butterworth SOS forward/backward, default absolute local maxima and
descending height with earlier ties, strictly more than 10 ms apart.
Verify first-largest log drop k over the 13 ranks against #2290.
Use exactly the first four, no gap gating. Retain clipped inputs.

First worksheet, skip header and first four columns for S04, round
numeric times to samples, deduplicate identical whole timing rows.
Credit a peak to the unique nearest mark within 2 ms inclusive in
the same half-open second. Exclude marks within 10 ms inclusive
of another retained mark anywhere in the file, including across
grid boundaries. Keep ties and exclusions as unsupported. Label
four clean matches by row multiplicity 4+0, 3+1, 2+2 or other.
Require at least three 2+2 seconds across at least two dates with
4+0 and 3+1 also present on those dates per corpus for a descriptive
check. Stop at coverage on an unsupported corpus.

## Test if supported

Extract unpadded raw [-2,8) ms cuts at the four detected peaks.
Abstain on any incomplete or constant cut. Use first maximum of
absolute normalized autocorrelation at integer lags from 2 through
5 ms inclusive, converted to ms. Compare with natural log RMS on
the same demeaned samples. Apply namesupport's unique minimum
summed absolute deviation from two pair medians among three
balanced splits. Require >=75% reduction against one median and
positive one-cluster cost. Compute lag costs in integer samples to
preserve exact ties since unit conversion cancels. No tuning.

Report offers, withholding, unavailable, unsupported, exact and
wrong 2+2 offers over all and clean seconds by corpus, date, and
class. Compare 4+0 versus 2+2 offer rates, effects of each date
omission and exact partitions per 2+2 opportunity. Require higher
2+2 than 4+0 offer rate and more exact partitions than log RMS
overall and on omissions with both classes for a directional
pattern in each corpus. No assignment of physical sources,
unobserved callers, identities or verified noise.
