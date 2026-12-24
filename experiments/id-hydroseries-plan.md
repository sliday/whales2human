# Does spectral similarity extend to the next distinct transient?

[#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151)
and [#2154](https://github.com/DenisSergeevitch/whales2human/pull/2154)
ranked simultaneous marks. [Stereo paths](id-driftvoice.md) compared
candidate histories. Here exclude the simultaneous counterpart entirely
and compare the next versus second-next mark of one time-defined run.
No assumption of common biological source.

Pool the 12 already downloaded windows from #2149, #2151 and #2154.
Use their fixed offsets and 3 ms temporal links from seconds 23–52.
Ignore previous retrieval decisions. Split on consecutive 48 kHz gaps
over one second as in #2149. Timing alone gives 40 runs of at least
three marks (24 May, 16 June), 163 overlapping triples over 11 windows.
Require >=10 runs on >=3 windows per date. Keep the empty window visible.

For each consecutive triple (i,j,k), compare 48 kHz mark i to the
192 kHz counterparts of j and k only. No temporal information in scores.
Use #2151 10 ms Hann 3–20 kHz magnitude cosine. Credit one for greater
similarity to j, half on ties. Compare to absolute log RMS difference
and to both spectra measured 30 ms earlier. Report mean cosine
difference and accuracy. Average triples within run, then runs within
window, then windows within date. Also report nonoverlapping triples
starting at the first mark of each run, reverse receivers, and the
subset where the farther candidate is at least as close in level.

Randomize whole paired marks jointly within each run 4,999 times
(NumPy default_rng seed 2154), preserving all mark content and run
sizes without self-matches. Report plus-one upper-tail fractions by
date as order diagnostics, conditional on the runs. Omit each window
in turn. Require >=60% spectral accuracy, higher than level and
background, positive cosine difference, >50% on every window omission
and nonoverlapping check, and <=.05 order tail on each date. No
interpretation as caller, species, or listener evidence. Existing
recordings have been studied. No additional downloads.
