# Do new echo traces precede shorter click intervals?

Exploratory reproduction by @mussolene with OpenAI Codex. Both analyses previously
saw all outcomes on sw17_196a (Azores, day 196 of 2017, all 27 dive records
treated as one encounter across midnight). No training, reserved date, second
animal or independent replication. [S-AZORES-ECHO](../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)
is the CC0 Dryad v1 release by Tønnesen et al. Use the original data and echo
MAT files pinned in [this manifest](sonar-prefix/inputs.sha256). Use the
authors' focal CLclean times in seconds on the same tag clock, without offsets.
Use every prey array with knots, ignoring the scalar missing fields in dives
17, 21 and 23. The two files cover the same recording. No inference about
unmarked sounds, listeners, social signals or confirmed captures. Trace
annotations depend on later clicks. These are retrospective comparisons.

[The closest test, #624](../theories/failed/echo-pace.md), used echo delay on
this same deployment to predict one gap. Here a new trace should shorten
the next three gaps even against a stable scene with the same final count
if novelty matters beyond scene density. The earlier pooled difference
was about -5 ms. Different eligible events might explain its attenuation.

Count a trace from first through last knot inclusive. At each distinct
first knot take one event. An old trace started strictly earlier and still
covers that click. Keep centers of seven consecutive CLclean marks all in
CLreg with each gap 150 to 1500 ms inclusive. Chronologically match once
per dive without replacement to a qualifying center with no onset there,
5 to 90 s away either way. Other nearby onsets allowed. Require equal old
counts (primary), then separately equal total counts including starts.
Use depth interpolated linearly from CLreg_depth at CLreg, pitch_per_click,
mean of preceding three gaps, last gap. Absolute limits 30 m, 10 degrees,
25 ms and 25 ms. Minimize sum of squared differences scaled by limits
among unused controls. Break ties by earlier time. Also halve all four
limits under the old-count rule.

Subtract preceding three-gap mean from following three-gap mean, then
subtract the control change. Repeat with one gap and with last minus
penultimate preceding gap as a lead check. Report pooled and mean of
dive means. New check on the intersection of already matched onset
times under old and total rules, no rematching. For each three-gap
estimate report percentile 2.5 and 97.5 over 10000 resamples of dive
means with replacement (NumPy default_rng 77 reset per estimate), and
leave one dive out. These describe within-record variation only. Require
the upper bound below zero under both rules on shared events for a
robust shortening here. Otherwise retire that prediction. No common
support means inconclusive. Faster clicking could itself reveal traces.
Check against the earlier implementation and recount paired changes.
