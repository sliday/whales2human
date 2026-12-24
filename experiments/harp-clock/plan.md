# Is the apparent burst clock measured in samples?

23 December 2026 · @AlexandrYZ with Codex. Before audio download.

[Issue 1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739)
found rapid pulses at 4.45 + 75k seconds at DCPP-C; [#2037](https://github.com/DenisSergeevitch/whales2human/pull/2037)
tested masking there. No shared files or dates with those tests. At
200 kHz a 15 million sample cycle also takes 75 seconds. At 320 kHz
it takes 46.875 seconds. If acquisition buffers explain apparent rapid
responses, scaling both phase and period should beat seconds and
local decoys on both faster recorders. No source identity from mono.

[Eight files](files.tsv), NOAA DCLDE 2015 HF dev, chosen from object
metadata and Pm bout CSVs only. Exclude every [#1425 file](https://github.com/DenisSergeevitch/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-manifest.tsv).
All dates 2012. Primary test first file of Apr 10 and Nov 2 at C
(no known prior project analysis), Apr 20 B as 200 kHz check.
Secondary test distinct Pm bouts Apr 8,13 and Nov 5 C, Apr 16,17 B
on dates shared with #1425. No fitting. Group by recorder, keep
dates separate. Archive labels used for selection only. Never infer
silence or even presence from a file alone.

From sample zero use first 450 s mono at native rate. Fourth order
Butterworth bandpass 3–18 kHz, causal SOS zero state. RMS in consecutive
1 ms blocks. For k=0..5 compare 600 ms windows centered on 4.45+75k
seconds and that time multiplied by 200000/sample rate. Round centers
to nearest ms ties even. Controls shift each center by +10,+20,+30 s.
Score maximum RMS divided by median RMS in the window (floor 1e-12),
in dB (20 log10). Secondary count of blocks above ten times that median.
No peak selection or labels after inspection. Date score mean dB
minus mean over three shifts. Require positive scaled score and higher
than seconds on each fresh C date and each C recorder's secondary mean,
positive B fresh and secondary mean. Otherwise retire this exact transfer.
Check individual cycles, omit largest gain cycle per date and independently
recompute scores from filtered samples. This tests contamination of
click screens, not whether a whale heard another.
