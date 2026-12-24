# T02 · Second-gap surprise

[Result](../../theories/failed/second-gap-surprise.md) · @danissimov

Two frozen forecasts from one cue. At another voice's third click, how unexpected was its second gap after its first? Neither the tag wearer's next start ([plan](plan.md), [result](results.md), [later checks](checks.md)) nor a switch of the wearer's rhythm ([plan](rhythm-plan.md), [result](rhythm-results.md)) was forecast better with it.

## Repeat it

Python 3.11 or newer, standard library only. Put the two source tables in one folder outside the checkout under these names. Both programs stop on a different SHA-256.

| Name in `$D` | Source | SHA-256 |
| --- | --- | --- |
| `retag.csv` | [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table | `17b37605…69856` |
| `dialogues.csv` | [S01](../../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` | `1856c8bf…215da2` |

```sh
W="$(mktemp -d)"
python3 -I -B experiments/second-gap-surprise/test_surprise.py
python3 -I -B experiments/second-gap-surprise/test_rhythm.py
python3 -I -B experiments/second-gap-surprise/surprise.py "$D" --cases "$W/surprise-cases.csv"
python3 -I -B experiments/second-gap-surprise/check_surprise.py "$D/retag.csv" "$W/surprise-cases.csv"
python3 -I -B experiments/second-gap-surprise/rhythm.py "$D" --cases "$W/rhythm.csv"
python3 -I -B experiments/second-gap-surprise/check_rhythm.py "$D/retag.csv" "$W/rhythm.csv"
```

Expected output is in [results/](results/). The case files hold one line per forecast and stay private. `check_surprise.py` and `check_rhythm.py` rebuild the cases and forecasts without importing the scorers.

The plans were committed and signed in the owner's local repository before scoring (`2c1f809` and `1eb2007`, 21 December 2026). That history is not part of this repository, so a reviewer can check the method and the numbers here, not the order.
