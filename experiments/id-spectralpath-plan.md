# Does spectral motion within a coda help separate two catalogue labels?

Exploratory after [#1395](id-waveform.md) used median spectra and
[#2114](https://github.com/DenisSergeevitch/whales2human/pull/2114)
tested timing and pulses. Reuse its same 102 S01/S07 clips from
[#1754](id-pooledlag.md) with 5560 or 5561. Enroll only January 23
2005. At crop end predict the catalogue name on February 3 and 17,
the later days with both labels. No independent caller, listener or
behavior. Changes of orientation, reverberation and overlapping callers
could produce motion shared by unrelated animals.

Take [#1399 matched anchors](id_pulse.py) in click order and require
at least four. As in [#1395](id_waveform.py), at each anchor k take
44.1 kHz mono samples k−44 through k+43, Hann taper, 88-point real
FFT, sum squared magnitudes in six 3 kHz bands from 2 to 20 kHz,
upper edge excluded except final band. Divide by summed band energy
(all zeros if silent), add 1e-12 and take natural log. Subtract the
mean vector of the first two clicks from the mean of the last two.
Compare with the median vector of all clicks and a motion control
using windows shifted 1323 samples earlier (30 ms).

Use [#1802](id-tailgate.md) cost per query and reference, log of one
plus absolute x39 sample difference plus one minus centered cosine
for x9..38 and again for c0..29. Add one minus centered cosine
for the motion vector. Flat profiles have similarity zero. Compare
with baseline, motion alone and adding either control instead.
Take the lower median cost per label, half credit on ties. Report
correct per name and day, average accuracy equally over names then
days. Repeat with clean=1, type 1+1+3 and both, filtering both sides.
Require five percentage points over baseline overall, gains on each
day separately and in clean and same-type means, and higher main-panel
score than either added control. Two dates cannot validate deployment.
