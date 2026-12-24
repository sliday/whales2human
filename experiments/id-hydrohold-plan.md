# Does spectral retrieval agree with timing on an unfiltered query stream?

[Earlier retrieval](https://github.com/DenisSergeevitch/whales2human/pull/2151)
selected only first-recorder transients with a timing match. Spectrum
did well in June. Here score **every** first-recorder peak before
consulting time links. Exploratory, no source or identity labels.

[Manifest](id-hydrohold-manifest.csv) lists all 24 later 55 s pairs
by deployment from the central ZIP directory of [Jankauskaite et al.](https://doi.org/10.5281/zenodo.17282717).
Select the earliest later minute and the final full minute before
each annotation's end minute. May 12 UTC 09:28, 09:32, 09:57, 10:05
and June 13 UTC 12:58, 13:04. Twelve bounded member ranges total
53,206,324 bytes. Hard limit 60 MB new downloads. No replacements.

Use #2149 preprocessing and detection, #2151 10 ms demeaned Hann
spectral magnitudes at 3–20 kHz and cosine distance. Rank against
every second-recorder peak at 22–53 s for each first peak at 23–52 s.
Withhold if fewer than three candidates. Otherwise issue only with
best-to-second distance gap divided by second distance strictly
above 0.20457400070136805 as frozen in #2151. No recalibration.
Save scores before applying time labels. No time in ranking.

Use fixed #2149 offsets +5, +6 and −304 ms as primary. Separately
re-estimate per-file offset using #2149's disjoint first 20 s block
to check drift, without changing scores. For both, count first peaks
with any second peak within 3 ms, and issued links inside tolerance.
Compare against four shifted offsets ±0.5 and ±1 s. Report total
issues, time disagreements, issues among unlinked peaks, share of
linked peaks retrieved correctly and agreement among all answers.
Do not interpret timing disagreements as proven errors. Show each
window and pooled dates separately. Require coincidence above every
shift per window, >=90% agreement, >=25% recovery of linked peaks
and <=10% issues on unlinked queries per date, under both offsets,
with >=10 linked and >=10 unlinked per date. Otherwise no general
transfer claim. Report reclassifications under local offsets.

## Diagnostic after observing 26 decisions for one candidate

Count distinct candidates and maximum multiplicity among issued
answers by window. Withhold all issues to any candidate selected by
more than one issued query in that window. Compare against keeping the
same count of highest original gaps per window (query index breaks
exact ties). Preserve all denominators and compare under both offsets.
This uses a full batch on previously scored windows.
