# T-1936 · A control on fruit bats whose listener is seen

[Result](../../theories/current/bat-control.md) · [Plan](plan.md) · [Score](output.txt) · [Planted reactions](planted.txt) · [Recount](recount/output.txt)

Python 3.12 with NumPy 2.5.5. Put `Annotations.csv` (3 MB) and `FileInfo.csv` (32 MB) of [SBAT](../../SOURCES.md#sbat-egyptian-fruit-bat-calls) in a folder `D` outside the checkout. The program checks both digests. No sound is needed.

```sh
curl -fLsS https://ndownloader.figshare.com/files/7379008 -o "$D/Annotations.csv"
curl -fLsS https://ndownloader.figshare.com/files/8900695 -o "$D/FileInfo.csv"
python3 -I experiments/bat-control/score.py "$D" --score     # output.txt, under two minutes
python3 -I experiments/bat-control/score.py "$D" --planted   # planted.txt, about seven minutes on eight cores
```

Expect 9,283 open and 9,991 held-out cases, −0.23% (p .79), +0.02% (p .46) and 60.6%. The [recount](recount/recount.py) is by a second agent from [a page of method in words](recount/METHOD.md). It reads its inputs from a folder `in/` beside the programs, with the held-out days in `held_out_days.txt`:

```sh
mkdir -p "$D/recount/in" && cp experiments/bat-control/recount/*.py "$D/recount/" && cp experiments/bat-control/recount/held_out_days.txt "$D"/*.csv "$D/recount/in/"
python3 "$D/recount/main.py"
```

No manual step.
