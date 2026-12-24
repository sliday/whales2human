# L029 · Predict the spectrum before the next row is known

T02 · @Shalimov04 with OpenAI Codex · 24 December 2026.
[The spectral mirror](https://github.com/DenisSergeevitch/whales2human/pull/2387)
saw a shift of .112 toward A in 194 B1–A–B2 sequences on these
same S62R recordings, .011 with another assignment. Its midpoint,
time-asymmetry adjustment and eligibility involve B2. A real
forecast from A alone should beat B's history plus recent ambient
voice context on a list made before B2, under both assignments.
That would distinguish immediate predictive value from a movement
statistic on completed triples. Also saw [#1017](../theories/current/spectral-imitation.md)
and used these data in local L025 and L026. All spent. Exploratory
only. Test a continuous spectrum, not a vowel or meaning.

## Inputs

Use all 33 [S62R](../SOURCES.md#s62r-remote-codas) sheets and WAVs
pinned by paired-opening.sha256. Times below use one recorder per
file, no channel offsets. First worksheet, rows in sheet order,
positive numeric cells only, round to nearest sample (ties even).
Keep first four clicks if at least four, strictly increasing, with
50 ms on both sides. Drop exact repetitions of the four samples
after the first occurrence. Ignore later clicks. Order by first
sample then worksheet row (1 based). Retrospective grouping remains.
Use the channel mean, 96 kHz, cut the inclusive segment from 50 ms
before click one through 50 ms after click four. Release only 60 ms
after click four. No filtering outside the cut.

Methods adapted from [the original programs](https://github.com/tot1342/whales2human/tree/f92d03cf30f481305ea03f8e13a40c5db2783fbf/experiments/spectral-mirror)
and [#1056](remote_shortage.py). Use the following calculations.

- For each click take strongest absolute sample in [−2,+4) ms
  of its mark after Butterworth bandpass 2–24 kHz (order four,
  SOS forward and reverse). Measure [−1,+2) ms around that peak
  on independently high-passed audio (800 Hz, same filter design).
  Also four consecutive 3 ms windows starting 30 ms before the
  peak. On each, Hann taper, squared 2048-point real FFT magnitude
  divided by window sample count, average within each of 24 equal
  log-frequency bins from 1500 to 12000 Hz, left closed.
  Average the four noise vectors per click, take componentwise
  median across clicks Q. With S each click's signal vector take
  10 log10 max(S−Q,.1 S) per band, remove that click's band mean,
  componentwise median over clicks, then remove band mean again.
  Use a floor 1e−30 before log. Require positive summed Q and
  median summed click power >=10 times summed Q, and <2 samples
  above .99 absolute raw amplitude per signal window.
- Primary pulse interval in ms as in remote_shortage.coda_ipi.
  Same bandpass, search peak includes +4 ms. Absolute Hilbert
  envelope over [−.5,+8] ms, median removed. Normalize each
  autocorrelation by its zero lag, average over clicks, take
  largest local maximum at lags ceil(1.8 ms) through floor(5 ms),
  interpolate by a parabola through adjacent samples. Require
  all four usable and >=3 individual maxima within .05 ms.
- Second assignment uses exactly the same spectra but bandpass
  1.2–22 kHz by 801-tap Hamming window FIR, centered convolution.
  From strongest absolute sample in [−2,+4) ms take 7.5 ms of
  absolute amplitude, smooth with nine-sample box, same length,
  divide by maximum. For each envelope and their average maximize
  Pearson correlation of overlapping parts at integer sample
  shifts [floor(1.8 ms),floor(5 ms)). Use the average envelope's
  lag if >=3 individual lags differ by strictly less than .06 ms.
  First maximum wins throughout. Discard undefined measurements.

## Forecast and attempt to disprove it

Apply separately per assignment. All comparisons in sample time.
For each qualified A at release t take B1 as the latest qualified
onset with release by A's first mark. Require B1 and A at least
.10 ms apart and B1 release at most 15 s before A's onset.
Abstain if another qualified row with onset later than B1
and pulse interval within .05 ms of B1 was released by t.
Use only the first qualifying A by release (row to break ties)
for each B1. Do not replace a missing endpoint.

For a row use its 24-band vector. From qualified rows released
in [t−60 s,t] other than A use H, the mean of the last three
by onset within .05 ms of B1, including B1, and G, the mean
of all rows in that history. Both default to B1 if empty.
Use D, the last by onset within .05 ms of A in that history,
default G. Predict B2 as .70 B1 + .20 H + .10 A. Compare copying
B1, own .80 B1 + .20 H, replacing A by G (primary context),
replacing A by D (same voice, earlier), and replacing it by
2G−A. Ties by onset go to higher sheet row for latest.

B2 is the first qualified onset in [t,t+15 s) with interval
within .05 ms of B1. No extra condition using A or future rows.
Missing or unresolved means no score. Flag any intervening sheet
row with >=2 marks and first onset from t through just before B2
that is not qualified, and B2 within 100 ms of t. Assess removing
each flag separately. No assumption that the next recorded match
is the next biological call.

Mean squared dB error over bands. Average over decisions within
file then files within group then groups equally. Use #1056
grouping with suffixes pooled and numbers <=5 apart in a year
chained over all 33 names. Report each group. Sign flips on
whole groups (enumerate all including identity), range after
one-group deletions, and score on matched file/B1/A/B2 triples
shared by both assignments. Show a concrete miss. Require >=25
measured decisions and >=4 groups per method. With sufficient
support retire this rule if either method ties or loses to G.
A lead needs >=2% gain over G and own by both methods, positive
gain after each deletion and flag exclusion, beating copy, D and
reverse, <=5% of signs at least as good, and gain on >=10 shared
cases. Otherwise inconclusive. Independently rebuild the decisive
measurements and verify the time cut by truncating the input.
No confirmation or claim of identified callers.

## Arithmetic correction after the first score · 24 December 2026

The first run at 297aae0f9 followed the parent program's floating
geomspace boundaries. It placed 3 and 6 kHz in the preceding band
because the computed edges were higher by less than 1e−11 Hz.
Independent direct Fourier reconstruction exposed this difference.
Report both runs. Use the written left-closed intervals for the
decision, i.e. edges ceil(32 times 2 to the power j/8) in Fourier
indices for j=0 through 24. Freeze this fix before the corrected
score. No other change.
