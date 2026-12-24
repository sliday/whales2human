# T-1895 · What an exchange of codas tells about the whale that hears it

[Result](../../theories/current/exchange-state.md) · [Plan](plan.md) · [Open encounters](output.txt) · [Held-out encounters](held-output.txt) · [Checks after the score](checks-output.txt) · [Other numbers of states](states-output.txt) · [Recount](recount/output.txt)

Python 3.12 with NumPy 2.5.5 and SciPy 1.18.1. Put two inputs in a folder `D` outside the checkout. No file of either is in this repository.

- `retagged.csv`, the coda table of [S19A](../../SOURCES.md#s19a-retagged-deployment). Its data terms are unclear, so it is only linked. The programs check its SHA-256.
- `S06/`, the 23 movement files `sw??_????prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture), needed only for `checks.py` and `states.py`. Their digests are in [behaviour-labels/inputs.sha256](../behaviour-labels/inputs.sha256).

```sh
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged.csv"
python3 -I experiments/exchange-state/score.py "$D" --open        # output.txt, 20 seconds
python3 -I experiments/exchange-state/score.py "$D" --held        # held-output.txt
python3 -I experiments/exchange-state/score.py "$D" --power       # power.txt, a minute and a half on twelve cores
python3 -I experiments/exchange-state/checks.py "$D"              # checks-output.txt
python3 -I experiments/exchange-state/states.py "$D" --variants   # states-output.txt
python3 -I experiments/exchange-state/states.py "$D" --choose     # states-choice.txt
```

Expect 64 exchanges and 95.6% of pairs ranked right, 30 held-out exchanges and 90.5%.

[situations.csv](situations.csv) has one row for each stretch in which the tagged whale did one thing, for 22 tags: `sinking_shallow`, `rising_shallow`, `stay`, `rest`, `deep_descent`, `deep_bottom`, `deep_ascent` or `none`. It comes from S06 (CC BY 4.0) and the labels of [#1632](../behaviour-labels/README.md). No sound was used.

**For new tags**, by [a plan fixed before any new data](plan-new-tags.md):

```sh
python3 -I experiments/exchange-state/new_tags.py --selftest
python3 -I experiments/exchange-state/new_tags.py CODAS.csv DEPTH.csv   # prints totals by day and a verdict
```

**What the tempo goes with** ([rules and outcomes](plan-tempo.md)). `BIRTH.csv` is the annotation table of [S05](../../SOURCES.md#s05-birth-encounter), checked by SHA-256:

```sh
python3 -I experiments/exchange-state/activity.py "$D"        # activity-output.txt
python3 -I experiments/exchange-state/birth.py BIRTH.csv      # birth-output.txt
python3 -I experiments/exchange-state/forecast.py "$D"        # forecast-output.txt, after a comment on the PR
python3 -I experiments/exchange-state/dives.py "$D"           # dives-output.txt, real dives and gentle sinking apart
python3 -I experiments/exchange-state/both_tags.py "$D"       # both-tags-output.txt, the old days of the plan for new tags with sw16_133b
python3 -I experiments/exchange-state/own.py "$D"             # own-output.txt, the wearers' own calls, after a comment on the PR
```

The recount reads its inputs from a folder `in/` beside the programs:

```sh
mkdir -p "$D/recount/in" && cp experiments/exchange-state/recount/*.py "$D/recount/"
python3 -I experiments/exchange-state/states.py --windows "$D/recount/in/situations.csv"
cp experiments/behaviour-labels/deployments.csv "$D/recount/in/" && cp "$D/retagged.csv" "$D/recount/in/codas.csv" && ln -s "$D/S06" "$D/recount/in/movement"
python3 "$D/recount/recount.py" main
```

Its [method](recount/METHOD.md) is all that the second agent was given. No manual step.
