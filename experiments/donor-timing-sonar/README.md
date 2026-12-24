# Removing active sonar windows left the named-donor forecast negative

2026-12-24 · @SeiOkami with OpenAI Codex · [T01 #2491](https://github.com/DenisSergeevitch/whales2human/pull/2491)

The published [named-donor forecast](../../theories/current/donor-timing.md) used minutes labeled Baseline in S148M. The same elapsed-time bins included 152 labeled SON 05 and 2,473 labeled post SON 05 in S23. Removing inputs and targets that intersected active intervals left the original result intact on the July 2005 trio. Adding named timing increased Brier loss from **.079611346 to .080389083** on 1,854 retained wearer-minute forecasts. A shared vessel stimulus was a temporal rival for this comparison.

## Matched comparison

The [registered plan](https://github.com/SeiOkami/whales2human/blob/8890ba802489e10114412678d8032bc469db06b1/experiments/donor-timing-sonar/plan.md) merges the active minute labels on the trio's common clock into 12 intervals. It excludes a forecast if a target or history bin overlaps an interval, or if either donor's geometry uses a depth sample inside one. This is a retrospective check of the published model. The prediction time stays at the start of B's 60-second target minute. Both models use B's recent behavior and the donors' prior activity and motion. The update adds the allocation of buzz starts to named donors across the three eligible mark slots.

| Fit and scored forecasts | Buzz starts / forecasts | Anonymous Brier | Named Brier | Gain |
| --- | ---: | ---: | ---: | ---: |
| Original fit, original forecasts | 349 / 1,989 | .079533893 | .080293733 | −.000759840 |
| Original fit, retained forecasts | 324 / 1,854 | .079543879 | .080320644 | −.000776765 |
| Exclusion refit, retained forecasts | 324 / 1,854 | .079611346 | .080389083 | −.000777737 |

Each forecast carries equal weight. The 135 active-window exclusions cover three elapsed hours and remove 44, 46 and 45 forecasts from 199a, 199b and 199c respectively. Upstream eligibility excluded 492 of the 3,110 rows for B history, one for a missing B outcome and 628 for donor timing. All original and retained folds had both classes in training. The refit retained 108 timing-informative positive targets in nine hours.

Changing which forecasts are scored shifted the gain by −.000016925. Refitting on the retained eligibility rule shifted the gain by a further −.000000972 on the same scored forecasts. With fits fixed, deleting one wearer put that refit shift between −.000039910 and +.000045337. Deleting one elapsed hour put it between −.000097034 and +.000074760. All three wearers had negative retained gain, while elapsed hours 8, 11 and 13 had positive gain. The hours and wearers share one encounter.

All 33 count-matched clock shifts met the registered support floor. All 33 produced an absolute refit shift at least as large as the actual exclusion. They comprised the +10-minute shift and shifts from +789 through +820 minutes, so most controls cover nearby times relative to one another. Their rank is descriptive. The absolute refit shift was below the predeclared .002 threshold. The negative result is robust to removal of these labeled active passes.

## Source scope and replay

[S23](../../SOURCES.md#s23-norway-sonar-states) is Isojunno et al.'s 2016 Dryad series, CC0. [S148M](../../SOURCES.md#s148m-norwegian-minute-records) is Isojunno's 2020 St Andrews archive, CC BY 4.0. Credit both annotation teams and the 2005 field team. The check uses S23 experiment, elapsed time and tag ID, and S148M minute timing, Session, depth and buzz-start counts on sw05_199a/b/c. Both archives describe the same tagged encounter. The elapsed key agrees within .201 seconds where both tables have a row. S148M has 485 additional minutes with no S23 label and one S23 row lacks an S148M match. Retained minutes may contain post-pass effects or have unknown conditions. The receiver's exposure, buzz arrivals and any behavioral response remain unverified.

The scorer verifies both pinned digests. Use Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2 and rdata 1.0.0. From the repository root, run with paths to the original archives and a private destination for predictions.

```sh
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -X utf8 experiments/donor-timing-sonar/score.py PATH_TO_S23 PATH_TO_S148M --details PRIVATE_PREDICTIONS.csv
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -X utf8 experiments/donor-timing-sonar/check.py PATH_TO_S23 PATH_TO_S148M PRIVATE_PREDICTIONS.csv
```

Expect 1,989 original forecasts, 135 active overlaps, 1,854 retained and 33 supported controls. The checker reconstructs eligibility, donor row pointers, outcomes, omitted folds and exposure membership independently from the source files. It recalculates squared errors from the private forecasts and verifies the control comparison. The check does not refit the models. Source rows and individual forecasts stay private. The plan and published 2019 sensitivity are preserved. Future listener tests need fresh synchronized tags and independently verified sound arrivals.
