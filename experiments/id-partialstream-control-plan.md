# Stress test with extra peaks

Following c220c25af, check susceptibility to signals missing from
the worksheets. Retain every original prefix, mark and decision.
Insert channel-one absolute local maxima from a fourth-order 3–20 kHz
Butterworth bandpass run forward and backward over each file. Set
threshold to eight times median absolute deviation about the median
divided by .67448975, minimum separation 50 ms. Keep peaks in the
original horizon farther than 10 ms from every worksheet timestamp.
This offline probe uses future audio. Extra peaks have unknown origin.

Alongside forced spectral assignments, try one fixed abstention
diagnostic. Accept the closer track only if the distance to its
two-vector mean is no greater than the Euclidean distance between
its own two early unit spectra. No threshold fitting. Compare extra
assignments, worksheet A/B hits and errors, third-row assignments,
and one-active trials where a missing track is called before and
after insertion. Also count assignments in empty horizons. A drop in
assignments has a coverage cost. No unlabelled peak is automatically
a false positive.
