# Replay of T-2617

Standard library only, Python 3.11 or later. Get the three tables from the links in [SOURCES.md](../../SOURCES.md) (S02, S28V, S782M). The program checks their SHA-256.

```sh
A="pacific_coda_data.csv rsos211737_si_002.xlsx hvj6k.csv"
python3 -I day_style.py $A --count                     # counts.txt
python3 -I day_style.py $A --control 1 300 nolink      # one line of control.txt, about 2 minutes; no name: all 41 worlds
python3 -I day_style.py $A --score                     # result.txt, about half a minute
python3 -I recount.py $A                               # recount.txt, a second program written from the plan's text
for p in "1 3" "2" "4 5 6" "7" "8"; do python3 -I checks.py $A $p; done    # checks.txt, chosen after the score, about 15 minutes
python3 -I check.py $A 4999 attacks                    # check.txt, the reviewer's own program, about half a minute
python3 -I halves.py $A                                # halves.txt, check B for lengths one click apart, after the score, about 5 minutes
```

**Not exactly repeatable:** the p-values of the halves test (first half of a day against the second) change from run to run by a few thousandths, for example .1470, .1436 and .1426, because the program orders days by memory address. This touches four lines of `result.txt`, one of `checks.txt` and the column "halves move together" of `control.txt` (1.7% instead of 1.3% for `nolink`). All links and all other lines of `counts.txt`, `result.txt`, `recount.txt`, `checks.txt` and `check.txt` came out the same. `halves.py` has its own order and gives the same p-values in every run. Of the 41 worlds in `control.txt` only `nolink` was run again. The program was left as it was scored.

**Copies:** "within 2 ms" depends on rounding when gaps differ by exactly 2 ms. `check.py` counts all such pairs as copies and keeps 17,717 calls, `day_style.py` keeps 18,045. Days, runs, pairs and the link agree. `day_style.py` also asks that the gaps of a call stand in the first columns.

[Plan](plan.md) · [page](../../theories/failed/day-style.md). No source rows are included. The values by day in `result.txt` derive from S02, S28V (CC BY 4.0) and S782M (CC BY-SA 4.0). Those from S782M are shared under the same terms.
