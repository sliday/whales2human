# Does a waveform maximum actually return to the same BLE pulse?

Post hoc stress test. Mutualerrors and linkcycle identified two
interior returns involving outsider calls. We know the calls, exact
time pairs, early links and correlation strengths. No residual
distribution has been inspected. Weakclock used independent receiver
clock estimates on a different deployment. #2324 checked one-way
proximity to ungrouped peaks. Here recompute both signed alignments
for every strict event return. No candidate replacement.

- Use the 194 locked scenarios (191 distinct pairs) from linkcycle.
  Derive the two predicted centers from the independent early links.
  Reproduce #2327 absolute Pearson maxima on channel 2 over ±160
  frames, earliest tie, at 16 kHz. Check scores against weakangle
  and weakreverse within 1e-8. For each direction subtract the
  timing-selected receiving mark from the maximizing center in
  that receiver's sample coordinates. Retain the signed sum as
  closure error. Report maxima at search boundaries and exact ties.
- Freeze a joint screen before reading errors. Require both absolute
  residuals at most 16 frames (1 ms, the existing peak tolerance)
  and absolute signed sum at most one frame (integer resolution).
  No tuning, cross-recorder clock fit or extra realignment. Save
  residuals and admission before joining correctness labels.
- Describe signed and absolute residual and sum distributions with
  median, quartiles and 90th percentile. Show each criterion and
  their intersection for natural mutual timing pairs, separately those
  passing both original waveform reviews, by panel, date, and number
  of wrong directions. Count lost correct calls and retained errors.
  Keep mask scenarios separate and detail both previously seen
  counterexamples. A retained error defeats perfect protection.
  Windows share samples and the two maxima can be mathematically
  dependent. Neither clock accuracy nor source identity follows.
