# Social-coda extension to study 19, 2026-12-23

Additional exploratory test designed after the Norway results and a check of
coverage, matching, clocks and sensor geometry. Written before linking any
Dominica acoustic pattern to absolute orientation. These recordings were
reused in earlier projects. No implication for a listener or destination.

## Inclusion and target

Use the S19A retagged annotations (SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856),
the S06 v2 PRH files and T-686 retag_context.csv
(dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda).
Keep Focal=1, nClicks>=3, all active intervals positive and total within
5 ms of Duration, motion ok, view_risk=dual_credit=0. Remove sw106b, 114b,
119b and 133b for known compass risks. S19A times in seconds within each tag,
no TagOnTime alignment or additional sw133a offset. Check the T-686 turn
-6 to -1 s numerically to detect indexing errors. The tag is presumed to
be on the annotated caller. This is uncertain, particularly across views.

Target = circular mean of S06 head (radians) for [-1,+1) s at onset,
using sample indices floor((TsTo+offset)*fs), left inclusive, right
exclusive. Require finite values and mean resultant >=0.8, median absolute
pitch below 45 degrees and median depth >=1 m in this window. At least
5 qualifying codas per tag. Keep sw103a UNID as its own label, remove
it and sw133a as a sensitivity. Head is a magnetic sensor-derived body
orientation, not speed, geographic position or course over ground.
Verify heading geometry against Aw and Mw.

## Prediction

Use the same model family and metric as Norway. Withhold an entire
deployment date (Tag without its final letter) and all its IDNs in
the training fold. Give equal weight to dates, to tags on each date
and to codas in each tag when scoring. Baseline T-686 depth_m/100,
vertical_ms, pitch_deg, roll_abs_deg and log nClicks. Add log first
and log median ICI and their two squares and product. Also score
the two log timings plus quadratic terms and log nClicks alone.
Predefined criterion for an interesting compass decoding: combined
model error below 90 degrees, gain >=5 degrees, wins on >= 2/3 dates
and upper tail <=.05 against 4,999 independent rotations of the
orientation of each date (default_rng(191224), group names sorted).
Check with synthetic timing as in Norway. Additional sensitivity:
date-level rotation uses the same offset for dates sharing any wearer
(transitive). This preserves dependence from recognised repeated animals.

## Near future, descriptive

Does rhythm improve prediction of body direction over simply continuing?
Take the same window quality criteria for [+20,+25) s, censor at known
release using the T-686 buffer, apply the 5-coda minimum again. Compare
holding the onset orientation unchanged, baseline including its cosine
and sine, and that baseline plus the acoustic features. No selection by
this result. A future pose is still not a path or a desired destination.
