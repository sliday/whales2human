# Does knowing the marked span repair a whole-clip search?

Exploratory @alitsvin follow-up to audioblindpulse 9248d3f8d and
audioblindorigin 9041dd777 on the same recordings. Blindpadding
predicted labels from margins, markcompetition tested worksheet
competition on Remote and S04, and #2175 searched seven peaks using
approximate boundaries. Here compare the same five-pick selector
with a span oracle and a centered control of exactly equal width.
The earlier reported whole-file results are known.

Freeze 2,656 screened and 109 unmixed trials, all 43 and 12 queries
respectively and all original #2144 references. Filter the entire
44.1 kHz mono file once with fourth-order Butterworth SOS 3–20 kHz
forward and backward. Find absolute local maxima by SciPy defaults.
Sort descending by height then earlier sample. Before greedy selection
restrict candidate centers to one of three inclusive windows. Use
the whole file, first through last original mark with 1,103 samples
each side (25 ms rounded up as a fixed guard), or exactly that width
centered on the file starting at floor((file length−width)/2).
The latter knows duration but no individual gaps. Never shift or
refilter the waveform. Greedily take five maxima more than 441 samples
apart. Keep saturation. No replacement for missing, incomplete or
constant raw cuts or zero profile. Record abstentions, count as no
success and separately report common support.

After selection match within 88 samples inclusive. Classify unmatched
picks before first mark, between marks or after last, and count those
beyond the padded oracle span. Track unique queries, recovered marks,
complete trains, changes in pick sets, gains and losses and deltas
by date and panel. Compare #2539 lag and profile scores with original
and whole-file, equal marks per clip, alternatives equally within
query × earlier date × rival, cells per query, queries per query
label, labels per query date and dates equally. Use 441 samples
[-88,353) demeaned, mean absolute energy-normalized autocorrelation
at lags 89–220, earliest peak by absolute lag distance and maxima
per floor(lag*10000/44100) bin by cosine, half ties within 1e-12.
Require a gain over both whole and center on mark recovery and both
scores across supported days to attribute a consistent benefit to
precise localization. No physical source or blind segmentation claim.
