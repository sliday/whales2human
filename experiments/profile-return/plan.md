# Does a returning spectral profile beat order and level?

Exploratory reproduction by @mussolene with OpenAI Codex. Both outcomes
were already seen. This plan records the replay, not a prospective test.
Use [S04](../../SOURCES.md#s04-may-recordings), sw140a_Coda_3.flac and
sw143a_Coda_8.flac (May 20 and 23, 2018). No train/test split. Both days
have been examined in this project. Unknown encounter overlap with other
excerpts precludes independent validation.

Take two hand-picked examples of apparent profile returns from an earlier
search on the same recordings. That search used similar first and third
spectra and an intervening different spectrum. This selects for success.
Replay only the four successive runs starting near 41.306, 41.894, 46.603,
47.371 seconds in the first file and 55.571, 59.679, 61.428, 65.022 in the
second. Require a unique run start within 2 ms of each time. These anchors
come from our waveform detector. No worksheet times, roles or labels.

Decode complete mono 60 kHz files to float samples. No clock offset.
Apply a third-order Butterworth bandpass (2 to 25 kHz, SOS forward and
backward). Take the square root of the nonnegative part of the three-sample
moving mean square. Find local maxima at least 2400 samples apart with
SciPy find_peaks. Keep indices strictly above 1700 and below length minus
800. Divide by the larger of 1/32768 and a 1001-bin median filter on maxima
of complete 60-sample blocks from sample zero, reflected boundaries.
Require a ratio of at least eight.

Repeat the filter on the original samples with edges 3 and 24 kHz.
Compare samples [270,720) relative to each peak to earlier copies at integer
lags 150 through 300. Use absolute cosine similarity, first maximum, at
least 0.7. Within each floor(lag/4) bin split on gaps over 0.5 s. Keep
3 to 20 peaks spanning at most 3 s. Require alternating bins A B A B.
This offline grouping can use later samples and does not identify a whale.

Follow [@alitsvin's #2161](../id-reversaltest-plan.md) contrast on these
groups. Take the first two clicks of each early run and last two of each
late run. Require 50 ms between stages. Exclude the whole case if any
selected 10 ms raw cut starting 2 ms before a peak reaches 0.999 in
absolute value. Demean, apply a symmetric Hann window and normalize the
3 to 20 kHz inclusive FFT magnitude vector to unit Euclidean norm per
click. Average per doublet. Dot the early A minus B contrast with the
late A minus B contrast. Positive favors keeping the same bins, negative
favors swapping and zero ties. Also report cosine and repeat the sign
rule with natural log RMS of demeaned raw cuts and with spectra 30 ms
earlier. Starting order always favors keeping the bins here.

As sensitivity checks report the clipped score separately, move each
spectral window by either 1 ms and enumerate all choices of two unclipped
clicks per run with the primary window. Each case is one comparison.
Abstain on missing runs or insufficient support. A spectral advantage
fails if order or level gives the same choice. A stable path or recorder
level could explain agreement. Unlike #2161 these runs need not overlap
or reverse order. No future behavior, recipient, time horizon or caller
identity is predicted. A new test would need independent source tracks
with order reversals and level matching.
