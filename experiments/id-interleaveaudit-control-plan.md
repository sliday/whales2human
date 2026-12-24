# Does the contrast require this pair's prefix?

After seeing 85/93 Remote exact assignments (25/30 reversals, tied
by level on reversals), keep every primary pair and score the same
six choices after the following changes. No change to primary test.

* Within each file or S07 clock, use each other pair's early spectral
  contrast in place of this one's. Keep the donor oriented by earlier
  start. For the target, average all other donors before averaging
  over pairs then groups. Report the original on that support, and
  separately donors with the same sign of early A minus B log RMS.
  Cases without a donor are ineligible, no substitution from other
  recordings. This preserves persistent file differences.
* Divide every demeaned cut into ten contiguous 1 ms bins with
  boundaries rounded to nearest sample. Form a unit vector of bin
  RMS levels and repeat the contrast with this envelope. Also divide
  each bin by its RMS (zero stays zero) before the Hann FFT, then
  repeat the spectrum comparison. Keep the original grouping, test
  separately on reversals and after dropping each group.
* Check Remote against an order rule chosen from S04 alone. For each
  early four-mark ordering choose the most frequent exact answer in
  the primary S04 panel conditional on that ordering. Share ties,
  giving 1/6 on unseen patterns. Apply without fitting on Remote.

Describe a pair-specific contribution only if there are at least
ten targets across three groups with same-sign donors, the matched
spectrum gain is positive overall and on each group deletion, and
the normalized spectrum exceeds envelope and S04 order prediction
on all Remote groups combined. Otherwise retain the original lookup
result with the confound unresolved. Donors can include later events.
