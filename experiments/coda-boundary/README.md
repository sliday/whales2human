# T-1832 · Type-change turn point

[Result](../../theories/failed/type-change-turn.md) · [Plan](plan.md), frozen in [b18122cc4](https://github.com/danissimov/whales2human/commit/b18122cc4) before any outcome was read · [#1832](https://github.com/DenisSergeevitch/whales2human/pull/1832) · @danissimov

Does the tag wearer start next more often right after another whale changed to an unexpected call type? Not shown: adding the first cue left the forecast of who starts next unchanged on the development dates (−0.011%) and made it worse on the later dates (−15.0%).

**Corrected in [#2502](https://github.com/DenisSergeevitch/whales2human/pull/2502).** The first cue marked type pairs that were rare on other dates, and 28 of its 46 flagged development cases were repeats. [local-plan.md](local-plan.md) freezes an audit and a retest with a cue learned inside the recording: 7 of 18 against 66 of 135, fail by the frozen rule on a slope of the wrong sign, and too weak to exclude a moderate effect.

## Repeat it

You need Python 3.11 or newer and the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment). The program stops if its SHA-256 is not `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. No data is stored here.

```sh
T="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/coda-boundary/test_score.py     # 5 tests passed, no data read
python3 -I experiments/coda-boundary/score.py "$T"     # results/score.txt, ends VERDICT FAIL
python3 -I experiments/coda-boundary/check.py "$T"     # results/check.txt
python3 -I experiments/coda-boundary/score.py "$T" --power   # results/power.txt, about 80 s
```

| File | What it does |
| --- | --- |
| [score.py](score.py) | Selects the cases by the nine rules of the plan, learns both tables on training dates and scores the three forecasts. |
| [check.py](check.py) | A second count that shares no code. It rebuilds the cases and compares change with repeat inside each date, with no fitted model. |
| [test_score.py](test_score.py) | Each selection rule on a made scene, no use of the future in the features, a planted effect found and a sham not. |
| [local.py](local.py), [local_check.py](local_check.py) | The audit of the review points and the retest with the local cue, and its second count. |
| [results/](results/) | Printed output of the three commands. Counts by date only. |

```sh
python3 -I experiments/coda-boundary/local.py "$T" --audit   # results/local-audit.txt, about 4 min
python3 -I experiments/coda-boundary/local.py "$T" --power   # results/local-power.txt
python3 -I experiments/coda-boundary/local.py "$T"           # results/local-score.txt, VERDICT FAIL
python3 -I experiments/coda-boundary/local_check.py "$T"     # results/local-check.txt
```

Expected: 163 development and 37 later cases, the wearer next in 79 and 25. Both programs give these counts on every date.

A [tempo-bin variant](../coda-boundary-tempo/README.md) with its own programs in [prefix-transitions](../prefix-transitions/) fails in the same way.

Nothing here can be repeated from the sound. Roles and types are the source authors' labels.
