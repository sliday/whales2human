# L030 · Does the forecast work equally well in reverse?

Local T02 · 24 December 2026 · @Shalimov04 with OpenAI Codex.
These are exactly the [L029](../theories/failed/prefix-spectrum.md)
S62R streams. I know its forward gains and the backwards movement
statistic in [#2387](https://github.com/DenisSergeevitch/whales2human/pull/2387).
Reversing a movement statistic changes sign nearly by construction.
Reversing a prediction gives a real alternative. If the spectral gain
is about the immediate past, it should be stronger going forward.
A local background or a slowly moving source could help both ways.
Exploratory falsification, no new data. Freeze before reversal.

## Primary

Use the full corrected [L029 specification](prefix-spectrum-plan.md)
including all numerical constants, first-four signal, same filters,
row times, two assignments, losses and groups. Preserve spectra and
pulse assignments. For a mark with first sample s, fourth f and
release f+5760, use −f as its new start and −s+5760 as new release.
This reverses the time order of entire prefixes, not each waveform.
Run the exact same selection and prediction anew in both directions.
Keep only files with measured targets both ways for the comparison.
Report availability including unmatched files. Do not require the same
target or partner when reversing.

For each direction subtract update error from context error in dB²,
average per file, then within the L029 group, then groups equally.
Take forward minus reverse gain in each common group. Report all
and the range of mean differences deleting each group in turn.
Enumerate every whole-group sign choice including identity for a
one-sided tail (ties within 1e−10). Require at least 25 measured
forecasts each way and four groups per method on common files.
At support, retire time specificity of the rule if reverse equals
or beats forward for either method. Retain a directional lead
only with a forward advantage >=.50 dB², all deletions positive,
tail <=.05 for both methods and passing the paired check below.
Otherwise inconclusive. This cannot invalidate a gain measured
going forward. It tests an interpretation of that gain.

## Same target check

For each scored forward forecast with B2, hold the baseline,
the target and every weight fixed. Seek one *later* A-like row
with pulse within .05 ms of earlier A whose first mark is at
least 100 ms after the fourth of B2 and at most 15 s later.
Require at least 100 ms from the fourth of A to the first of
B2 too. Define centre as halfway from the first to the fourth
mark. Require later centre lag from B2 between .5 and 2 times the
earlier centre lag inclusive. Choose closest lag to earlier lag
in seconds, tie earlier first mark, then lower worksheet row.
Replace only the 10% current A by this future spectrum. Report
the later error minus original error on these decisions with the
same averaging. The later spectrum is forbidden in a real forecast.
Require >=10 matched cases and positive difference per method for
a directional lead. No matching on measured spectral differences.
Independently rebuild both checks.
