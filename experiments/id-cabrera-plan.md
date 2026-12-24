# Does a repeatable short lag distinguish sperm whale from dolphin click bouts?

Locked after metadata selection and before signal scoring. S300G lists a
related catalog. Unlike #1399 and #1535 this is a specificity challenge
outside the caller library. It is not a test of identity.

Use Zenodo 20702261. Single-file A1 clicks, unflagged files, no other
annotation touching the file, >=5 s. On each common date use the closest
pair by file clock. P/D selections 75/73, 142/150, 255/253, 1029/1035,
1119/1108, 1296/1291. Secondary use all 24 eligible clips on those dates.

Central five seconds at 240 kHz. Zero-phase fourth-order Butterworth
bandpass 2–24 kHz. Select eight highest absolute local peaks separated by
>=50 ms with >=10 ms on both sides. No amplitude gate. In each centered
20 ms window subtract mean, autocorrelate, divide by zero lag. For each
chronological odd/even half take the pointwise median over its four
windows and the first maximum from 2 through 5 ms inclusive. Score the
absolute difference of these two lags. Stop if eight windows unavailable
or zero energy. Peaks can be noise.

Primary contrast D minus P discrepancy averaged equally over dates.
Enumerate all 64 date sign flips, one-sided inclusive. Require positive
mean, tail <=.05 and positive mean after removing each date and each
August block (4–8 or 24–27). Also require positive contrast using
within-date class means on all eligible clips. Report all dates and
counts meeting the <=0.10 ms agreement rule separately by label.
As a diagnostic repeat using continuous first vs last four windows.
One deployment, hours between recordings, no independent source labels.
No threshold tuning and no inference about the species of a single peak.
