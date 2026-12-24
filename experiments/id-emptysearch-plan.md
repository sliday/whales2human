# Does a forced seven-peak search propose splits in unmarked intervals?

Exploratory specificity control by @alitsvin after the known search
losses of [#2247](https://github.com/DenisSergeevitch/whales2human/pull/2247).
[#1477](id-detector.md) searched full recordings for four-mark patterns.
[The background check](id-negative.md) classified S07 labels.
[#2165](https://github.com/DenisSergeevitch/whales2human/pull/2165)
inserted peaks after known prefixes. #2190 replaced a single mark.
Here there are no supplied prefixes, target marks or other worksheet
marks in the control interval. At the end of the filtered excerpt,
count a proposed partition. Unmarked clicks, echoes or changing
background could drive it. No assumption of silence, claim of a false
attribution, independent caller, listener or behavioral outcome.

## Frozen opportunities

[Support plan 0d4472309](id-emptysearch-support-plan.md) fixes the
translation, gap exclusion and interval order before waveform scoring.
Use [#2247 positions](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv).
In each recording keep original contexts by earliest finish, then
start, then integer index, discarding overlaps. Round outer marks
outward to 50 ms grid points and extend 45 ms both sides inclusive
before overlap checks. In that order assign the closest translation
on the same grid, earlier first on ties. Require full containment,
no common samples with any original or prior control context and
no numeric click in the entire first sheet (Remote all columns,
S04 index 4 onward below header, round seconds to nearest sample
ties to even). No waveform selection. Support is 388/391 Remote
(three source overlaps) and 146/146 S04, same date groups as #2247.

## Replay both sides

Use channel one, Remote 96 kHz and S04 60 kHz. Apply fourth-order
Butterworth bandpass 3–20 kHz forward and backward in SciPy SOS form
to the whole inclusive context. Sort local absolute maxima (default
find_peaks) excluding first and last 20 ms by amplitude descending,
earlier on ties. Greedily take seven at >10 ms separation. Use raw
[-2,8) ms demeaned cuts, Hann FFT 3–20 kHz inclusive, unit magnitude
vectors. Abstain on missing, constant or degenerate spectra. Flag
absolute clipping >=.999, keep trials. Verify original search picks,
scores and issued masks, independently check control positions.

Use [the identical #2247 parameters and classifier](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id_detecttransfer.py)
on all 63 unordered bipartitions. Inputs are explained fraction,
centroid distance, gap between best two residual costs and agreement
with the unique log RMS grouping. Ties within 1e-10 use zero distance
for spectral ties and zero agreement for either tie. Opposite-panel
population scaling from #2167. No fitting. Require score at least
.6386461593711293 on Remote or .7195215232941661 on S04.

## Decision

Require controls to issue less often than paired searches and no
more than 10% of all control opportunities in each panel and after
dropping each date group. Ten percent is a diagnostic tolerance
for proposals, not an estimated false positive target. Report all,
files, date groups, omissions, equal file weight, and by original
row count. Show both issued, one side only, neither, unscorable,
clipped and 1+6 splits. Distinguish fewer proposals due to incomplete
inputs. Repeated recordings and Remote filename proxies limit date
independence. Do not select thresholds after looking at the results.
