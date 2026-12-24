# Does absolute tempo add to relative timing on later dates?

Exploratory after [#1414](id-pair.md), [#1544](id-cepstrum.md) and
[#1754](id-pooledlag.md), with counts and prior results seen. At crop
end compare catalogue agreement for 5560 vs 5561. Use #1754 S01/S07
features. Fit only 23 Jan 2005 and score every later day containing
both labels (3 and 17 Feb). No caller localization or listener outcome.

Use nine padded relative gaps x0..8, with tempo defined as log of
(S07 mono WAV duration minus one second for crop padding) divided
inside the log by number of positive gaps. Missing detections can bias
tempo. Compare relative gaps alone to gaps plus tempo and tempo alone.
Standardize each column by pooled training population SD, dropping
constant columns. Assign smaller squared distance to arithmetic
training centroid per label. Equal distances get half credit. Report
hits by ID, average recall equally across IDs then dates. As a control
predict from the more frequent training label for each catalogue type
(equal or unseen gives half). Type has privileged annotation access.

Require at least five points improvement over gaps and positive gain
both days, also positive pooled date-mean gain after removing all
#1754 shared-audio flags and when restricting to 1+1+3, refitting each
time. Report the joint restriction. Show both day omissions. No tuning.
Repeated recordings and repertoire can mimic individuality. No inference
of speaker identity beyond this closed pair.
