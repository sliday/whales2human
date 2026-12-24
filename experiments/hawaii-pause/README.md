# T-1672 · A pause after another whale's coda, off Hawaii

[Result](../../theories/failed/hawaii-pause.md) · [Plan](plan.md) · [Output](output.txt) · [Checks](checks-output.txt) · [Weak calls](weak-calls.txt)

Python 3.12 with NumPy 2.2.6. No sound is read. Put three files in a folder `D` outside the checkout. The first is a derived table of [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437), now in this repository with the digest we pinned. The second comes from the open [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475), pinned by commit. The third is [S19A](../../SOURCES.md#s19a-retagged-deployment), whose data terms are unclear, so it is only linked. The program checks all digests ([inputs.sha256](inputs.sha256)).

```sh
G=https://raw.githubusercontent.com
cp experiments/near-join-calls.csv "$D/"
curl -fsSL $G/svetamorag/whales2human/40980b30c9e11f9f50fb6a470bce9d8fc2a22bec/experiments/hawaii-within-group-ipis.csv -o "$D/hawaii-within-group-ipis.csv"
curl -fsSL $G/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged.csv"
python3 -I experiments/hawaii-pause/score.py --selftest
python3 -I experiments/hawaii-pause/score.py "$D" --tags     # 0.74, p .002
python3 -I experiments/hawaii-pause/score.py "$D" --power    # the plan's table
python3 -I experiments/hawaii-pause/score.py "$D" --score    # output.txt
python3 -I experiments/hawaii-pause/checks.py "$D"           # after the score
python3 -I experiments/hawaii-pause/risk_sets.py "$D"        # added in review: each start is compared with silences still running
python3 -I experiments/hawaii-pause/weak_calls.py "$D"       # weak-calls.txt, added in review: without calls of weak direction
```

`risk_sets.py` compares every row of the score with a plain double loop written from the plan. Expect 152,458 comparisons, none already over, and without the call on the 1.5 ms line a raw HR of 0.894151 against 0.894152 in `recount.py`.

The recount by a second agent reads its three tables from a folder `in/` beside the program, so copy it out of the checkout first:

```sh
mkdir -p "$D/recount/in"
cp experiments/hawaii-pause/recount.py "$D/recount/"
cp experiments/far-groups-codas.csv "$D/near-join-calls.csv" "$D/hawaii-within-group-ipis.csv" "$D/recount/in/"
python3 -I "$D/recount/recount.py" --score --worlds 400     # 0.986, far groups 0.985
```

Expect 70 starts against 76.4, 0.97 (0.74–1.27) and `NO PAUSE AS LARGE AS ON: remote 2022-23, tags 2018`. Runs take from ten seconds to two minutes on eight cores. No manual step.
