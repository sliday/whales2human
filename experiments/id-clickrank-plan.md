# Can external training recover the quieter row before suppression?

[#1480](id-clutter.md) learned a filter on already suppressed Remote
detections. [#1477](id-detector.md) and [#1508](id-transfer.md)
used four-mark interleavings. [#1561](id-stitch.md) received times.
[#1622](id-peakquality.md) filtered another array using a query.
Here rank every absolute local maximum **before** suppression, train
only on S04 and Remote, and test the seven-slot retrieval on
[#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175).
The quieter-row deficit is known (44.19% versus 73.81%). The 2005
marks were originally linked using tuned acoustic detections. No new
independent reference or physical-source inference.

## Training and frozen features

Channel one on all 27 S04 and 33 Remote recordings with #1472 input
hashes. First worksheet, first unique timing rows, nearest samples.
Remove marks within 10 ms inclusive of any other. In each file take
seven consecutive survivors within 2 s, greedy chronological order
without reusing a row or overlapping audio intervals. Include all
row counts. No clipping exclusions in training. As in #2175 round
endpoints outward to a 50 ms grid with 25 ms margins plus 20 ms
filter context, require complete coverage. Native sample rates.
No S07 audio, decisions, date or labels enter fitting or scaling.

Use fourth-order forward/backward Butterworth 3–20 kHz and absolute
local maxima. Label the highest peak within 2 ms of each supplied
target positive, ignoring other maxima within 2 ms. Negatives are
the 100 strongest remaining peaks per interval plus up to 100 evenly
spaced indices in the remaining time-sorted list. These are non-target
positions and may include other clicks. Pool both corpora. Standardize
by training population moments and fit a logistic regression with equal
total class weights summing to sample size, unpenalized intercept and
half squared slope norm added to summed loss.

Features are log ratios on bandpassed audio. Divide peak by RMS pooled
over flanks [-18,-8) and [8,18) ms, by RMS over [-2,2) ms and by
maximum absolute value over ±2 ms inclusive. Divide RMS over [-.25,.25)
by RMS over [-2,2) ms. Divide each of four RMS values over [-8,-2),
[-2,0), [0,2), [2,8) by flank RMS. Round offsets to nearest sample
and floor each amplitude at 1e-12 on unit scale. No fitted cutoff.

## Evaluation

Use exactly #2175 boundaries, context and all 67 verified PCM intervals.
Keep seven peaks greedily separated by >441 samples under each ranking,
earlier ties. Compare learned versus absolute height and the first
local ratio alone. Reproduce the original height picks. Match within
88 samples. Report total marks, complete sets, and mean within-row
recall on 35 doubles separated by median raw demeaned reference RMS,
per date and date omissions. Replay both frozen #2167 gates to measure
exact two-row proposals requiring complete membership. No tuning.
Require quieter-row gains of at least five points over both controls,
positive after every date omission, no loss exceeding five points on
louder rows and at least three extra complete doubles over each. Each
gate must retain at least as many correct proposals as under height.
Report failures or tradeoffs. All comparisons are exploratory.
