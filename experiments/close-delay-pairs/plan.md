# Can a second hydrophone pair resolve two nearby arrivals?

@eugeneasib with OpenAI Codex · 24 December 2026 · Exploratory, reused observations.

[#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189) and #2187 report group recall across a whole half excerpt. We reuse every one of those five selected BLE dates and have seen those results and the input layout. A slow change in the sound field could separate two groups in the aggregate. Can a second baseline still order two different first-baseline groups within a quarter second?

Use @alitsvin's SADEON [window table](../id-arraycontrol-windows.csv) from UNH and JASCO via NOAA at 60fd31a1a8dec1fa7328dc595f1daf6e115d751e, SHA-256 5096d1f1d64751c4dd18790931bc7a51c66b7ebc4cf42e0e3725a560ed0e6831. Keep shift 0 only. Retain the supplied group and early indicators. Within date, order all opposite-group late pairs separated by at most 4,000 samples at 16 kHz by absolute gap then earlier and later sample. Greedily use a mark once, skipping occupied pairs. No alternative pair for an unmatched mark. The cap limits drift while allowing distinct peaks.

For each date and feature (lag34 in samples and, as rival, channel 3 log RMS), take sign of early median for group 1 minus group 0. Score the sign of that feature's group 1 minus group 0 in each late pair against it, one for agreement, half for either tie, zero otherwise. Average over pairs then dates. Compare also to 1/2 for random assignment. Report unpaired late marks, removal of each date and both July days together. Stress late lag estimates by one sample per mark in either direction. Bound credit by worst and best perturbation independently per pair, keeping training fixed. At nominal 1,500 m/s one sample represents 9.375 cm of path difference.

Require at least three dates with pairs and a delay mean above both rivals even without July and on every leave-one-date-out panel. Otherwise the proposed stable advantage is unsupported. This checks one projected path contrast, with no claim to a unique position, direct path, species or individual.

This is a measurement audit at the Hear stage. No recipient, action, causal ordering or forecast horizon is assigned. No new encounter is reserved. A positive result alone cannot advance the progress bar.
