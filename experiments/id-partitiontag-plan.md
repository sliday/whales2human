# Does an anonymous split survive a second channel on the same tag?

Exploratory transfer of [#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163).
[#1453](id-stereo.md) supplied prefixes and paired endings, [#1468](id-stream.md)
a single next mark and [#1508](id-transfer.md) four-mark interleavings.
[#2160](https://github.com/DenisSergeevitch/whales2human/pull/2160) matched
events across channels. Here compare independent eight-mark partitions
on the same simultaneous inputs, explicitly counting identical wrong
partitions. [#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159)
used shared mono crops, which supply no separate second channel.

## Eligibility before scoring

Use the verified [#914 join](stereo_caller_label.py) on sw061b, March 2
2015. Sort joined rows by start then clip number. Among 56 complete
same-REC pairs with positive overlap, 39 have at least four marks each
over 10 ms from every other mark on this tag. Take the first two and
last two such marks per row. No order or early/late gap constraint.
Round relative to crop start (row start minus 0.5 s) at 120 kHz. Choose
the lower numbered of the two clips covering all eight marks with
32 ms leading and 8 ms trailing context. This leaves 29 trials across
four 30 s clusters (12, 2, 9, 6). Use the first eligible pair per
transitively overlapping padded crop component over all 218 clips.
Do not replace exclusions.

Exclude identical whole channels, constant or nonfinite cuts, any cut
reaching .999 absolute magnitude, or any of the 16 decoded 10 ms cuts
repeated exactly within or between trials (exclude all involved).
Report whole-crop channel correlations and repeat excluding absolute
correlation >=.99. These channels share one recording and clock.

## Frozen comparison

Sort by mark time. Use [#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163)
unit Hann magnitude spectra on demeaned cuts from -2 to +8 ms, 3–20
kHz inclusive. Independently minimize summed squared deviations from
the two group means per channel. Primary 127 nonempty unordered splits,
secondary 35 equal splits. Count ties within 1e-10 as unresolved with
zero success and no agreement. Compare scalar log RMS of demeaned cuts
and the spectral rule 30 ms earlier. Record both masks up to swapping,
both correct, identical wrong, different wrong, only one right and
unresolved. Count one trial per pair. Report clusters, equal-cluster
rates, each cluster omission and accuracy among agreements.

Require at least 20 eligible trials across three clusters. Screen for
at least 70% equal-cluster both-correct, at most 10% pooled identical
wrong among agreements, and a five percentage point advantage in
both-correct over each control, positive after each cluster omission.
No tuning or replacement by the constrained secondary result.
High agreement alone cannot verify the row labels. Prior level results
on this tag make channel and annotation effects plausible. No caller
identity, independent animals, source verification or deployment claim.
