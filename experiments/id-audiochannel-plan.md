# Does only changing the WAV channel change the gallery decision?

Exploratory for @alitsvin. [#1535](id-outsiders.md) already shows
near-identical 2007 channels and identical peak decisions. The
[transferred verifier](id-verifier-transfer.md) compares binary
outputs there. [#1453](id-stereo.md) used the 2015 stereo tag for
endings. Here compare paired #2130 full and profile-only decisions,
confidence and rankings with unchanged times across channels.

Inventory the 40 local S07 stereo crops at 96 kHz and 219 at
120 kHz. Distinguish exact PCM copies using all frames. Report
waveform correlation and differing sample fractions, keeping the
known near-copy 2007 cohort separate. Different samples alone
cannot prove independent hardware. Use the same 13 #1535 clips
in 2007 and the 200 mapped S01/S19A crops in 2015, irrespective
of ID or role. Require valid 4–10 click timings, two live channels
and at least four distinct common click positions. Match the fixed
#1399 peak grid on each channel to the same S01 row. For each
jointly detected slot use the midpoint of both centers rounded to
44.1 kHz, fixing the identical cut on both channels. Polyphase
conversion, original 441-sample cuts and 30 profile bins. No
score-dependent exclusions. Record attrition and time differences.

Fit the prior #2130 balanced OVR models on all 231 labelled 2005
clips only. Full uses the same raw annotated count and padded
intervals on both views. Compare unique forced maxima, emitted
names or abstentions at .90, probability changes, full five-name
rank order changes and within-cohort inversions of confidence.
Repeat using nearest-example support of the same predicted winner
as a confidence ranking. Use half credit for ties and show
crossing events. Check exact duplication by scoring channel one
twice. Describe within-WAV sensitivity, no source accuracy or
independence claim.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiochannel.py ../inputs`.
