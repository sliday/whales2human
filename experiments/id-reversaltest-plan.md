# Does spectral contrast follow tracks when starting order changes?

[#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159)
had no reversals. Transfer that rule unchanged to [#1472](id-bootstrap.md)'s
33 Remote and 27 S04 files, separate panels. #1472 tested ungrouped
marks and [#1465](id-overlap.md) compared single endpoints. Here two
early doublets and two late doublets are supplied. Choose one of two
continuations. Worksheet grouping is the target, without caller labels.

Use channel one, native 96 and 60 kHz PCM16. Check the three #1472
manifests. From the first worksheet take numeric times (S04 after header
and first four columns), round to samples, retain first identical row.
Use all pairs with positive overlap in original spans. Remove each mark
within 10 ms inclusive of any other row in the file. Require >=4 left
each side. Select first and last two retained per row. Require >=50 ms
between the latest early and earliest late mark. Process pairs in row
order, dropping later pairs reusing either row. Timing audit before
scores gives 30 reversals among 93 Remote pairs and 10/60 S04.

Drop repeated full channels and pairs reusing any selected 10 ms PCM
cut from another retained pair, in filename then row order. Require
distinct cuts within pair and full support for early background.
Primary excludes pairs with absolute raw amplitude >=.999 anywhere
in a selected cut. Report inclusive sensitivity. Keep both starting
orders. Reversal means the track starting first among early doublets
starts second among late ones.

Use #2159 10 ms windows beginning 2 ms before marks, demean, Hann,
3–20 kHz FFT magnitude, normalize, average by doublet. Credit positive
dot product between early and late contrasts, ties half. Compare
log RMS, within-doublet interval, starting order, 21-bin RMS envelope
(use array_split), spectrum flattened by chunk RMS, and spectrum
30 ms earlier. No fitting. Compare reversal and unchanged strata
separately, averaging pairs within file then files equally per stratum.
Balanced accuracy averages these two means. Show pooled counts and
leave one file out. Group dated files by #1056's exact date table
and S04 day, keeping undated Remote suffixes together by stem for
sensitivity only. Show date/encounter omissions and files containing
both orders. No claim that all Remote files are independent days.

Require >=10 unclipped reversals in >=4 files per panel, reversal
accuracy >=75%, balanced accuracy >=75%, reversal margin >=5 points
over level, interval, envelope and earlier spectrum, and reversal
accuracy >50% dropping each file. No pooling to rescue sparse panels.

## After observing 29/30 Remote reversals

Hold the original trial sets fixed. Translate all spectral cuts by
−1 and +1 ms separately to test dependence on centering. Report
Remote reversal counts and equal-file accuracy. Compute the exact
paired one-sided tail for the spectral advantage over level, swapping
methods within each file as a block. Also report simultaneous omission
of both large undated Remote groups 203 and 223, and keep only files
dated directly by S120 or WAV header as a separate check. Compare
against level without changing the primary margins.
