# Can an acoustic confidence model decide which seven-mark splits to keep?

[#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166)
thresholded variance explained on single-row examples. Its level rule
recovered more pairs. [#1561](id-stitch.md) linked ordered local
assignments. #2163 supplied two rows. Here estimate exact recovery of
a fixed unordered spectral partition from **all** calibration cases,
including one and 3+ rows. Familiar panels and known #2166 outcomes,
exploratory transfer only.

Freeze #2166 e616e9fa0 primary unclipped selection, shuffled cuts,
63 partitions and tie convention. Require identical baseline decisions.
Target exact spectral credit before abstention, zero outside two rows.
Use explained fraction, Euclidean distance between spectral centroids,
runner-up minus best absolute residual sum of squares, and an indicator
that the level and spectrum minima are unique and agree. Use zeros for
distance and agreement on a spectral tie. No timing, order, file context
or annotation features. Compare against level partitions scored by
their explained fraction, and spectral partitions ranked by the #2166
fraction. Include the two original thresholds unchanged. As diagnostics,
drop agreement and separately use only the explained fraction in the fit.

## Cross-corpus calibration

For each direction train only on the other corpus. Standardize features
inside each fit, using scale one for constants. Logistic regression
with unpenalized intercept and 0.5 times squared slope norm added to
summed cross entropy. Weight files equally, weights summing to training
size. Use leave-one-file-out probabilities on training data to set the
lowest observed inclusive cutoff giving >=90% pooled correct proposals,
>=20 proposals in >=3 files and <=10% false splits among singletons.
Abstain everywhere if none qualifies. Refit all training files before
applying that cutoff. No updates from test scores or labels.

Report coverage among all windows, error per proposal, exact recovery
among doubles, false splits among singles, 3+ proposals and per-file
and date-group omission sensitivity without refitting. Compare all
rankings at the same global proposal counts as each original rule,
the fitted rule and 10%, 25%, 50%, 100% of windows (floor). Break
boundary ties by fractional inclusion. Also match each file's fitted
proposal count. Matched budgets are retrospective. Require in both
directions >=20 fitted proposals, <=10% error and <=10% false splits,
plus >=5 percentage points precision gain over both raw rankings at
the fitted budget globally and within files, retaining positive global
gains after each test date-group omission at the remaining fitted count.
Report failures without retuning. This assesses worksheet agreement
conditional on mark selection, never animal identity.
