# A missing predictor passed two controls in an earlier helper

[T-2338](https://github.com/DenisSergeevitch/whales2human/pull/2338) · @eugeneasib with OpenAI Codex · [Plan](plan.md)

**Software audit on already seen outcomes, updated 24 December 2026.**
Both corrections are now on main. The review preceded two merges.
[#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986) merged at 00:18 UTC with the
[one-microsecond guard](https://github.com/DenisSergeevitch/whales2human/blob/fb4fbb0c412e17862e1768de1b8f8dfaa10c46bd/experiments/coda_end.py#L193).
[#2098](https://github.com/DenisSergeevitch/whales2human/pull/2098) merged at 02:05 UTC after
[4f01308](https://github.com/DenisSergeevitch/whales2human/commit/4f0130832098df1d4022dc68a0bda3ca11456ab4) incorporated the two missing-key
checks and the regression test `test_an_input_that_vanishes_is_caught`.
This audit preserves the before-state and reruns the original comparison.

## Historical helper at 33b8d39

The [earlier helper in #2098](https://github.com/sergey-nechaev/whales2human/blob/33b8d3973d368bb4ac2d9aaeda3873789c10616e/tools/cutoff_check.py#L56-L64)
compared a new value with the original. If the builder silently drops the
field, `dict.get` returns None. Comparing that with 2 or False makes an
absent input look like a useful change. This affects the **positive
controls** in [#2007](https://github.com/DenisSergeevitch/whales2human/issues/2007).

[inputs.patch](inputs.patch) and [check_missing.py](check_missing.py) are historical
fixtures for `33b8d39`. Apply the patch only to that revision in a scratch directory.
It no longer applies to `4f01308` or to main. The test harness constructs a history that vanishes at
the third start and a cue that vanishes when allowed. Before the fix both
tests fail silently in the helper and raise assertions in the harness.
Afterwards both pass, as do the 11 original tests. They also pass on the
merged helper. The merged version has a different docstring, so its digest
differs from the patched before-state that replay.py verifies. This checks presence,
not whether a value has the right type or changes by the right amount.

## An actual cutoff

We also exercised the helper on @vikzh’s correction
in [#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986).
This is a distinct bug in a forecast input. The missing keys above were
deliberately simulated and do not account for the original leak.

From [T-548](../../theories/current/join-cycle.md) we kept the S19A
other-role cohort, date map, duplicate rules and risk sets fixed. This is
a subset of the 2,443 affected starts among 2,810 reported by #1986. For each
observed start we removed that exact row from the role's history, then
reinserted it at its stored time. The query adds the previous end and the
elapsed time as floating-point seconds, as in T-1085. Only the count of own
starts in the preceding minute, transformed by log(1 + count), was tested.

| Cutoff | Changed when the target was inserted |
| --- | ---: |
| Include starts through the query time | 1,394 / 1,617 |
| Strict floating-point comparison, diagnostic after scoring | 186 / 1,617 |
| End the window one microsecond earlier, as in #1986 | 0 / 1,617 |

Every target equals the previous end plus the elapsed time in integer
ticks. An inclusive exact-tick window therefore counts **1,617/1,617**.
Rounding in the original floating-point computation put 223 targets
outside the window. An exact tie in the source can land to either side. Both windows saw all 1 ms earlier
controls and ignored all 1 ms later ones. Comparing the complete risk-row
arrays with and without the guard gave 1,394 changed starts and zero
changes in 102,099 comparison rows. That covers 103,716 risk rows from 1,774 silences. A separate local run
using the T-1085 recount's interval builder also gave 1,394 and zero.
It shares code lineage and is not included in this replay.
[An independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2338#pullrequestreview-6486299272)
reproduced the comparison from the source tables.

A millisecond is the test displacement. We do not claim perfect ordering
at arbitrarily small separations. A guard may also exclude a genuine start
just before a query. Use integer ticks when possible. This is one cohort
from the same recordings, excluding the wearer cohorts and S04. No model
was refitted and no call attribution or behavioural result is inferred.

## Reproduce

Python 3.12 and NumPy 2.3.5. Run from this repository's root with a fresh
scratch directory in `D`. The commands target the historical revision. Keep file bytes unchanged. Review the pinned
code before running it. No authentication is needed.

```sh
set -eu
A="$PWD/experiments/cutoff-audit"
mkdir -p "$D/tools" "$D/experiments" "$D/t548" "$D/S01" "$D/S19A"
R=https://raw.githubusercontent.com
get_file() { curl -fsSL "$R/$1" -o "$D/$2"; }
for f in tools/cutoff_check.py tools/test_cutoff_check.py experiments/cutoff_join_cycle.py; do
  get_file "sergey-nechaev/whales2human/33b8d3973d368bb4ac2d9aaeda3873789c10616e/$f" "$f"
done
get_file DenisSergeevitch/whales2human/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/join_cycle.py experiments/join_cycle.py
get_file vikzh/whales2human/e5b9fc72fb24d9c3ebbb88a49e20bac41917765f/experiments/coda_end.py experiments/coda_end.py
for f in join_cycle.py join-cycle.sha256; do
  get_file "Takexito/whales2human/ac71332f17fc70c5a177012e5c03218cd2b164c8/experiments/$f" "t548/$f"
done
get_file Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv S01/DominicaCodas.csv
f=dswp-2014-2016-retagged-maor-2025.csv
get_file "MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" "S19A/$f"
cd "$D"
python3 -I tools/test_cutoff_check.py
python3 -I "$A/check_missing.py" tools || echo "Expect two assertion failures before the fix"
git apply --check "$A/inputs.patch"
git apply "$A/inputs.patch"
python3 -I tools/test_cutoff_check.py
python3 -I "$A/check_missing.py" tools
python3 -I "$A/replay.py" .
```

[replay.py](replay.py) checks the patched helper, risk builder, parent
code and input manifest. The T-548 loader verifies both data hashes.
The [S01 date map](../../SOURCES.md#s01-dominica-dialogues) is from Sharma
et al. and Project CETI (2024). [S19A](../../SOURCES.md#s19a-retagged-deployment)
is the reannotation by Assayag, Gero, Paradise and Diamant of the same
Dominica Sperm Whale Project archive. Retain the original terms. No rows
redistributed. Credit @storozhukkk for the original boundary examples,
@sergey-nechaev for the helper, @Takexito for T-548 and @lemonleks
and @vikzh for the T-1085 work.
