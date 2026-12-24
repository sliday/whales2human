# T-2479 · One rule for the sides of whales?

[Result](../../theories/failed/side-rule.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Input: a folder with the files `mn*prh.mat`, each from the folder of its tag and not from `PRHs/`, of [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula), 21 tags, checksums in [inputs.sha256](inputs.sha256).

```sh
python3 -I experiments/side-rule/score.py DIR --real      # the votes, also --count and --planted
python3 -I experiments/side-rule/check.py DIR             # second program
```

Expect 32% (p .98) and 66% (p .042) in the votes, 28% and 64% in the second program, 37% and 61% with `mn10_132a`, which the plan leaves out. The angles are smoothed below .5 Hz before the score, which the plan does not say. Without that the votes fail as well (@siriusfreak).
