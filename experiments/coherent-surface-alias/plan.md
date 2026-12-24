# Can another click's surface return fit a potential prey track?

Plan, 2026-12-23. @SeiOkami with OpenAI Codex. Exploratory annotation audit.

## Question and competing explanations

One nose-mounted tag recorded a focal sperm whale in the Azores in
July 2017. The archive groups echoes from the whale's foraging clicks
into surface, bottom and potential prey tracks. A delayed reflection
can arrive after another click. A potential prey label therefore may
fit both its credited click and a surface return from a different
click. One point can fit by chance. The question is whether the same
alternative emission sequence fits every actually marked knot of the
track. Compare the same knots first with a different emission chosen
independently per knot, then with an ordered reassignment by one
constant nonzero displacement in the cleaned click sequence. Expect
fewer tracks to fit coherently than knot by knot. Any surviving coherent
alternative is a timing ambiguity under the model. Empty candidate sets
exclude that model only on the covered clicks and at the fitted tolerance.
No listener, social signal, animal response, prey capture or online
detector is tested. The diagnostic uses the clock at the last marked
arrival with no biological prediction horizon.

[T-503](../../theories/failed/echo-clock.md) compared pressure clock
alignments and recovered a credited click at one knot of an already
surface-labelled track. It found that the preceding marked delay was
a strong comparator and that pressure products differed. This test
instead tries to account for whole prey-labelled tracks with alternate
clicks and requires success on omitted-dive surface controls.
[T-624](../../theories/failed/echo-pace.md),
[T-1906](../../theories/failed/echo-onset.md),
[T-1907](../../theories/failed/echo-recurrence.md) and
[#444](../../theories/failed/sonar-prefix.md) used echo labels for
click pace, novelty, recurrence or timing specificity.
[#2279](https://github.com/DenisSergeevitch/whales2human/pull/2279)
concerns seafloor returns and adjacent gap asymmetry.
[#2309](https://github.com/DenisSergeevitch/whales2human/pull/2309)
concerns independent witnesses of missing beats. No missing click is
imputed here.

## Source and exposure

Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg
Madsen (2020), [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134).
Pernille Tønnesen deposited [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg)
on 12 August 2020, CC0 1.0, [archive copy](https://zenodo.org/records/3981161).
See [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure).
The three views are from one tag deployment, sw17_196a. No held-out
encounter is reserved, and leaving a dive out of calibration only checks
transfer inside the deployment. This deployment was used in the work
above. Before this plan we read existing results, matched hashes,
inspected array shapes and pressure lengths, and checked exact equality
of the two cleaned clock arrays on all 27 dive IDs. The four common
dives 1, 2, 19 and 20 contain 496 surface, 1,736 prey and 680 bottom
cells of at least two native knots before eligibility screening. Dive 17
has surface cells only and lacks regular-click depths. Dive 27 has
truncated pressure and no surface cells. No new compatibility outcomes
were examined. The calibration and evaluation panels use only dives
1, 2, 19 and 20.

| File | MAT field and purpose | SHA-256 |
| --- | --- | --- |
| sw17_196a_data.mat | whale, CLclean and dive_no for clock check | 8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004 |
| sw17_196a_dive.mat | diving, dive_start, dive_end, depth_fs, depth_data and name | 64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6 |
| sw17_196a_echo.mat | echo, dive_no, CLclean, surface, prey and bottom | e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf |

## Which tracks and clicks count?

Verify SHA-256 before loading, 27 records in each file, dive_no equal to
1-based array position in echo and whale, diving.name equal to sw17_196a,
and identical CLclean arrays in the two files. Require the selected
dive's cleaned clicks to be finite, nonempty, unique and strictly
increasing. Check depth_fs = 25 Hz and require
abs(len(depth_data) - 1 - 25*(dive_end - dive_start)) <= 1 sample
on selected dives, with finite declared start and end. A clock or
schema violation for a selected dive stops the run for inspection.
The sample clock is dive_start + sample_index/25 in elapsed tag seconds,
with zero-based sample_index. Linearly interpolate pressure depth
between actual adjacent samples only. Drop a track if its common
coverage interval below includes any nonfinite or negative depth.
No extrapolation.

Enumerate echo cells in native MATLAB column-major order, within class
and dive. A track is one cell with at least two rows and exactly three
columns. Use all original rows, the first column as credited emission
time t and the second as positive two-way delay d. Ignore column three.
Never interpolate trace knots or drop a bad knot while retaining its
cell. Require finite t and d, and reconstructed arrivals a = t + d
strictly increasing in original order. Match each t to exactly one
CLclean click within an inclusive 0.001 s; reject a tie or no match.
The matched indices must be strictly increasing. Keep a reconstructed
a on the annotation clock even when matching required up to 1 ms.
Every credited click must be strictly earlier than its a and within
3.000 s of it. Require continuous depth coverage in every interval
[a - 3.000 - 0.040, a + 0.040] in native depth time so all reported
clock settings share the same eligible tracks. A missing class or
cell supplies no negative observation. Report exclusions in the
stated order: shape, t/d or arrival order, click match or index order,
credited travel window, pressure coverage.

For a knot with arrival a, the candidates are all listed clean
emissions e in [a - 3.000, a), including regular and rapid clicks.
Three seconds covers the nominal round trip for an effective surface
depth of 2,175 m even at 1,450 m/s. This is a bounded candidate search,
not a claim of complete acoustic detection. For speed c and an offset
delta to depth lookup only, define the equivalent-depth residual

    r(e, a) = (c*(a-e) - z(e+delta) - z(a+delta))/2.

Primary c = 1,500 m/s and delta = 0. This is the vertically reflected
co-located source/receiver approximation, with endpoint depths rather
than a guessed horizontal position. Residual tolerance allows for
tag position relative to the source, the surface path, environmental
differences and annotation error. It cannot validate the release's
labels, which may have used echo geometry. Tag depth is from a related
sensor product rather than a new measurement of arrival time.

## Calibration, rivals and positive controls

For each omitted common dive, use only eligible surface tracks from
the other three common dives at their credited emissions to set
thresholds. A calibration requires at least 20 such controls in each
training dive. For a track with residuals r1 through rk, take its median.
Let m be the median of those track medians, with each track contributing
one observation. Define track statistics M = max_i(abs(ri-m)) and
R = max_i(ri) - min_i(ri). Set B and S to the respective upper empirical
97.5th percentiles of calibration M and R, using sorted position
ceil(0.975*n) in one-based indexing, each floored at 1.0 m. Use inclusive
bounds with no rounding before comparisons. No other class or testing
dive can influence m, B or S. Within each fold, each evaluation class
uses these same thresholds.

For each eligible track in the omitted dive evaluate the following
existence tests, keeping the credited clean indices j_i fixed.

1. Credited fit. At e_i = CLclean[j_i], require M <= B and R <= S.
   This is the positive control on surface tracks. Report it separately
   for prey and bottom distractors without assigning either class truth.
2. Independent alternative. Every knot has at least one candidate
   with index k_i != j_i and abs(r_i-m) <= B. Different offsets and
   ordering are allowed, and no cross-knot spread limit is applied.
   This permissive comparator requires every knot to have an
   opportunity, while allowing chance matches at separate emissions.
3. Ordered alternative with varying displacement. Require an
   increasing sequence k_i, all k_i-j_i positive or all negative,
   and M <= B and R <= S. This sensitivity relaxes only the constant
   offset rule and is nested inside the independent comparator.
4. Coherent alternative. Require one nonzero integer h shared by all
   knots such that k_i = j_i+h and all k_i are present in their
   respective candidate lists. Require M <= B and R <= S. This is
   the primary test of alternative emission coherence.

These are binary flags. If multiple assignments fit, all count as one
compatible track. For the primary case list record the number of
compatible offsets and use the smallest absolute h followed by the
smaller signed h to show one reproducible witness. For a credited
control miss show cell ID, M, R and the two thresholds. For a
relaxed-only track record its flags. Compare both alternatives on the
same bottom track population as a distractor: bottom geometry need
not be distinguishable from surface geometry at all depths, so call
a bottom fit compatibility rather than a false positive. On known
surface tracks also report alternative fits, showing whether the
diagnostic would support multiple click assignments even when the
credited surface fit passed.

As an annotation coincidence check, among eligible prey tracks count
those whose every knot can be paired one-to-one in increasing arrival
order to knots of one eligible surface cell in the same dive, with
each reconstructed arrival within 0.001 s and a different matched
clean emission index. Do not infer absence of a surface return from
a noncoincidence. This check does not set the pressure thresholds or
the main verdict. Report matching cell IDs locally. No native rows
or exact timestamp lists are for publication.

## Decision and limitations

A scored common dive must have at least 20 eligible surface controls,
50 eligible prey tracks, enough training controls as above and at
least 90% credited surface-track recovery under the primary fit.
Report every failed or ineligible dive and all descriptive counts
that can be computed. Require at least three scored dives for a
directional conclusion. Equal-weight tracks within dive, then weight
the scored dives equally. Also report pooled numerators and
denominators, and recompute every primary equal-dive rate and
paired contrast omitting each scored dive, with the original
fold predictions frozen. This gives a leverage range, not an
encounter-level sampling interval. Bottom comparators are reported
per dive and with equal weights over scored dives that have bottom
tracks. There is one whale.

The primary comparison is the fraction of prey tracks satisfying
the independent alternative versus the fraction satisfying the
coherent alternative on the same denominator. Use the count of
independent-only tracks and the paired percentage-point difference.
To conclude that coherence rules out a practically visible portion
of the permissive fits, require at least 20 independent-alternative
prey tracks spanning at least three scored dives, at least a 10
percentage-point equal-dive reduction, and at least a 10 point
reduction under each scored-dive deletion. If a gate is missed,
report numerical incompatibilities or compatible counterexamples
without the directional aggregate claim. A single surviving
coherent track disproves unique assignment under the modeled
criterion for that track, subject to the positive control limits.
If held-dive positive controls are underpowered or recover too
few marks, report only model fit counts with their failed controls.
In particular, a prey track failing the model is then not evidence
against physical surface origin. Without independent waveforms,
even a well-calibrated fit cannot establish what created that echo.

Report the credited control, paired prey and bottom rates again
at speed 1,450 and 1,550 m/s with delta = 0, and at delta = -0.040
and +0.040 s with c = 1,500. Refit by the same procedure, evaluate
on the primary scored dives and indicate any sensitivity control
failing 90%. Never substitute a sensitivity run for the primary
decision. Report a length-stratified primary count for exactly two
knots and at least three knots in each class, without refitting
or applying a separate verdict.

## Replay

From the repository root, using Python 3.11.9, NumPy 1.26.4 and
SciPy 1.16.2, set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and
OMP_NUM_THREADS to 1 before starting Python. Point both commands
at the directory containing the three checksum-pinned files.

    python -I -X utf8 experiments/coherent-surface-alias/run.py <input-dir>
    python -I -X utf8 experiments/coherent-surface-alias/check.py <input-dir>

The implementation will emit deterministic aggregate counts, all
eligibility stages, thresholds, fold scores, sensitivities and local
cell locators for primary misses and compatible alternatives.
The independent checker will read original cells and reconstruct
the same primary candidate tests by a separate implementation.
Its check will include every primary per-dive eligibility count,
control fit, prey alternative flag count and equal-dive deletion.
Only permitted aggregate results and replay code will be tracked.
