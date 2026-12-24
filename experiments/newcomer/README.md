# T-1760 · A newcomer among hunting whales

[Result](../../theories/current/newcomer.md) · [Plan](plan.md) · [First season](first.txt) · [Second season](output.txt) · [Recount](recount-second.txt) · [Check after review](heard.txt)

Python 3.12 with NumPy 2.2.6. No download: the five tables are in [../adeon](../adeon), from @abarsegov's [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257).

```sh
python3 experiments/newcomer/score.py --selftest
python3 experiments/newcomer/score.py --first     # first.txt, the season on which the rules were made
python3 experiments/newcomer/score.py --power     # the plan's table, one minute on eight cores
python3 experiments/newcomer/score.py --score     # output.txt
python3 experiments/newcomer/heard.py             # heard.txt, post hoc: was the newcomer new, 15 seconds
```

Expect 237 cases, odds of leaving 0.88 (0.45–1.56) after a farther newcomer and 0.50 (0.19–1.00) after a nearer one, +1.7 m (−3.3 to +4.2) and `UNDETERMINED | NO SHIFT OF 10 M A MINUTE`. In these scripts and in the plan "heard" means "has a depth in the minute table". `heard.py` counts course windows too and gives the same two readings. The recount by a second agent reads its tables from a folder `in/` beside the program:

```sh
mkdir -p "$D/recount/in"
cp experiments/newcomer/recount.py "$D/recount/"
cp experiments/adeon/{first-minutes,first-pairs,vertical-minutes,heading-pairs}.csv "$D/recount/in/"
python3 "$D/recount/recount.py" second
```

No manual step.
