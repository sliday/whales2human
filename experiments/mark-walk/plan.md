# Do brighter pulses move their worksheet times earlier relative to the peak?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory measurement study

[#988](../../theories/current/may-arrival-order.md) considered rival pulses on the same two May dates. Here the same pulse can carry a systematic timestamp error. A fixed absolute level detector on a rising edge should mark a stronger pulse earlier relative to its peak. A peak or relative threshold rule need not. This tests a measurement bias at the submillisecond scale, independent of a decision about which whale started.

Use [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings). Verify all 27 S04 pairs listed in [inputs](../inputs.sha256) and [audio](../may-audio.sha256). Omit overlapping sw140b 19, 21 and 26 as in the [recording rules](../README.md#which-recordings-count). Include blank roles. Process each first sheet in row order after the header. As in [#757](../coupled_levels.py), take all nonblank cells from column E onward as ordered seconds from file start. Round to the nearest 60 kHz sample, ties to even. Use mono FLAC on the native clock in digital full-scale units. Treat each row as a putative series, never a known caller. File cuts are repeated views within 20 or 23 May 2018, potentially one encounter even across days. Keep S19A and other annotations of those days out. Results on both days were previously studied. There is no fit, blind sample or replication here.

Use half-open sample windows around a mark, 60 samples per millisecond. Exclude marks without full specified windows or with a competing worksheet mark (including duplicates) within the stated radius in either direction. Require nonzero energies on all windows scored. Omit no additional outliers. Check any local peak within ±2 ms inclusive on the undeformed waveform as the first largest absolute deviation from the mean over those 241 samples. Use 10 log10 for energy ratios. Break all selection ties by earlier mark. Missing worksheet marks cannot support absence. The waveform may include reflections, other pulses or receiver changes.

## Two clocks for a single pulse

Use marks isolated by more than 8 ms. Require local peak within ±1.5 ms, positive amplitude and no absolute sample ≥0.999 within ±2 ms. From the peak step backwards at most 30 samples (0.5 ms) for the nearest sample with absolute deviation below half the same peak, using the same 241-sample mean. Drop if none. The second landmark is one sample after that crossing. Compute landmark minus mark on both clocks in microseconds. Positive means the annotation leads.

Hold recording, mark ordinal (one based) and row length fixed. Sort eligible marks by time within each stratum and take pairs 1–2, 3–4 and so on. Drop a leftover and any pair separated by more than 60 s, by less than 1 s or differing by less than 6 dB in peak amplitude (20 log10 ratio). Score the louder mark's offset minus the quieter mark's offset, then take the median over pairs within each date. Reverse selection by chronological order alone as a drift control (later minus earlier).

Support requires ≥30 pairs and ≥3 files on both dates. A useful effect must be at least 50 microseconds (three native samples) for each landmark on each date, exceed the absolute chronological control, and stay positive under every one-file deletion. Otherwise retire the prediction if support suffices. This is a retrospective audit of precision. Changes in pulse shape and missed early paths could also move either landmark.

## Audit

Run `python3 -I experiments/mark-walk/run.py` from the project root, passing the external S04 directory as the single argument and then repeat with `check.py`. Print eligible counts and misses by recording or date, and check the decisive score with a second calculation. Use deletion ranges for leverage, without treating correlated measurements as independent trials. No claim of hearing, intent, source identity or causal response. The purpose is to decide which measurements to trust before a listener test. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes the need for independently timed observations.
