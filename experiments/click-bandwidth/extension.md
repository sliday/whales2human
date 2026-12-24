# Longer recording windows · 23 December 2026

The first run returned 21 native-reference opportunities on four
California dates (1, 2, 1 and 17). One date met the ten-opportunity
coverage requirement. On the separate Svalbard collection there was
one opportunity. Preserve both results in [results.csv](results.csv).
I had seen those results when making this amendment. I had inspected
only metadata for the four files below.

Keep the same success and failure gates in the [original plan](plan.md).
Test on [four additional dates](extension.tsv), entirely outside the
first waveform panel. Use longer contiguous coverage from a documented
Pm bout. Freeze these intervals UTC before scoring. SOCAL-R development
labels are the same version as in the original panel. The DCPP-C
evaluation table SHA-256 is
`baab43e73728b710cb4eaf8a644c8aead535400b69656d7e5e42db24ee200239`
at the corresponding `hf_eval` path. Use the first 600 s of each file
within the named bout, with the following explicit offsets/durations.
For 8 Nov use 420 s to stay within the label. For 11 Mar start 735 s
after the file starts, two seconds into the labeled bout rounded up
to the next five-second file-relative mark.

| Date UTC | Scored time UTC | #1425 file start UTC |
| --- | --- | --- |
| 2009-11-06 | 22:28:45–22:38:45 | 23:06:15 |
| 2009-11-08 | 22:45:00–22:52:00 | 21:30:00 |
| 2010-04-18 | 00:56:15–01:06:15 | 01:33:45 (also 17 Apr 23:41:15, ending 00:18:45) |
| 2013-03-11 | 02:27:15–02:37:15 | 03:30:00 |

The comparison files are from the [#1425 inventory](https://github.com/DenisSergeevitch/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-files.tsv).
Audio intervals and named bouts differ. Same-date whales cannot be
distinguished. The two November dates share a deployment and are 48 h
apart. The first and last scored clock times are boundaries, with the
last excluded. Arctic clips are omitted from the extension.

Split each interval into consecutive non-overlapping pieces of 120 s,
with the final 60 s piece on 8 Nov processed at its actual length.
Filter each piece separately. Apply the same window rules at each piece
edge. Sum counts within date and keep locators and the DCPP-C phase
screen keyed to the absolute sample index within the source FLAC.
Recount by both methods. Between-panel pooling would undo the purpose of
adding longer independent windows, so judge the original and extension
separately. A descriptive common-deployment sensitivity is reflected
in the site-balanced summary.
