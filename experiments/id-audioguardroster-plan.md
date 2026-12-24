# Does removing the companion requirement change #2540 decisions?

Exploratory @alitsvin check following audioguardvotes c66b82e0d,
which counted structural exclusions without scoring them. Pcmroster
audited minimum deletions, pairroster expanded the names and
audioglobalcut changed calibration. Here neither names per match nor
historical cutoffs change. The known paired outcomes include two false
agreement confirmations on shared PCM with hits.

Freeze the exact paired query clips per broad and unmixed panel.
Use the audioguardvotes structural universe on those clips. After
the audioscreen archive-wide 2 ms exclusions, require five clicks of
1+1+3 with five #2144 detections separated by ≥486 samples, three
distinct recording components, earlier same-day references with
different labels and max/min duration ≤1.10 over the three clips.
Unmixed additionally removes mixed components and #2144 exact or
partial cross-label endpoints. No fourth clip needed.

Before scoring any additions require the identical panel, evaluation
date and exact reference clip pair in the original audiopeakcut
e169736df slots with a single available historical x39 cutoff.
A query label never selects the cutoff. Check that the component
clock is date-specific. Calibration uses median of per-day historical
member medians excluding both reference components and requires
two earlier dates. Never extend to new pairs or dates. Count missing
keys separately from unavailable calibration. Stop at support if no
added slots qualify.

Replay audioguardreject 0d75c01c7 on both sides for height and
intervals. Keep its missing-search abstentions, closest native
lag, tie veto and inclusive cutoff. Agreement requires an identical
nonempty offer. Check every original slot. Compare paired, added
and union on calibrated and common searchable support. Separate
correct, wrong member, false outsider, withheld, days and clips.
Within query, earlier date and unordered name pair separately
require one distinct issued label and at least two winning PCM
components per audioguardvotes. Report changes on existing groups
and new ones. Expect added outsider errors if the companion
requirement screened them out. Absence of extra errors with few
or no opportunities cannot validate open search or physical labels.
