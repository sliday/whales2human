# Click counting protocol (blind)

Status: the clips are in `clips/` next to this file. Do not look for any other file in this folder or elsewhere.

You receive short underwater recordings of sperm whale clicks in `clips/`, each 6.00 s long, named by a random ID. Treat every clip the same way. You are not told why the clips were chosen. Do not read any other file, table, pull request or note about these recordings, and do not try to find out where a clip came from.

## For each clip

1. **Anchor.** Find the coda (a short patterned series of clicks) whose first click falls at 1.500 s ± 0.020 s. If no click is there, record status `NO CODA`.
2. **Assign clicks** that follow the anchor to that coda, applying these rules in order:
   - Rhythm: a gap longer than 1.0 s, or longer than 2.5 × the longest earlier gap of this coda, ends the coda.
   - Amplitude: a click's peak amplitude is within ±10 dB of the median of the coda's clicks so far, unless the whole coda shows a smooth monotonic trend.
   - Spectrum and waveform: similar spectral centroid (within ±25 %) and waveform shape to the coda's other clicks.
   - Inter-pulse interval (IPI), where it can be measured on both clicks: an IPI that differs by 0.1 ms or more from the coda's IPI means another whale.
   - A click that fails the IPI rule, or fails both the amplitude and the spectrum rule, is `other caller`.
3. **Echo.** A weaker click following a stronger click of the coda by a delay that repeats (±1 ms) after at least two other clicks of the coda is an `echo`, not a coda click.
4. **Label every other click** in the window as `other caller`, `echo` or `uncertain`.
5. **Status** of the clip, one of:
   - `CLEAN`: one coda, nothing flagged.
   - `SPLIT`: the series breaks into two codas or mixes callers.
   - `ECHO`: one or more coda-like clicks are echoes.
   - `AMBIGUOUS`: signal-to-noise below 10 dB on any candidate click, clicks overlapping within 20 ms, or the rules conflict.
   - `NO CODA`: nothing at the anchor.
6. **Record** N, the number of clicks you assign to the anchored coda.

## Output

Write one CSV to the path you are given, with one row per clip and these columns: `clip_id, status, N, coda_click_times_s, other_clicks (time:label;...), ipi_ms (blank if not measurable), notes`. Record times in seconds from the clip start, to 1 ms. Write the method you used (filters, plots, tools) in a short text file next to the CSV. Do not change a row after you have written it. If you revise one, add a new row with `revised` in the notes.
