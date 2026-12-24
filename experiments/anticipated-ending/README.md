# T03 · Anticipated ending

[Result](../../theories/failed/anticipated-ending.md) · @danissimov

At a caller's third click, its first two gaps forecast how much of the call is left. Does that forecast help predict when the tag wearer starts next? The first part held on 13 of 14 dates. The second failed.

[Plan](plan.md) · [Result in full](results.md) · [Checks specified after the first score](checks.md) · [Release screen](tempo-plan.md)

## Repeat it

Python 3.11 or newer, standard library only. This folder reuses the reader and case rules of [second-gap-surprise](../second-gap-surprise/README.md), which must be present. Make a private working folder `$W` whose `inputs/` holds the two tables under the names given there.

```sh
A=experiments/anticipated-ending
G=experiments/second-gap-surprise
python3 -I -B $A/test_ending.py
python3 -I -B $G/surprise.py "$W/inputs" --cases "$W/surprise-cases.csv"
python3 -I -B $A/ending.py "$W/inputs" --out "$W"
python3 -I -B $A/check_ending.py "$W"
```

Expected output is in [results/](results/). `check_ending.py` rebuilds both samples from the source table, computes the score a second way and ends with a largest disagreement of 2.7 × 10⁻¹⁰. The files written to `$W` hold one line per call and stay private.

`forecast.py` and `check_structure.py` are shared helpers from the owner's local series. Only their release screen, date panels and readers are used here.

The plan was committed and signed in the owner's local repository before scoring (`47d4380`, 21 December 2026), the checks after the first score (`1aca281`). That history is not part of this repository.
