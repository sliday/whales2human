# T-2013 · Does the first call foretell how long a conversation will be?

[Result](../../theories/failed/first-word.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Inputs: the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders.

```sh
python3 -I experiments/first-word/score.py S19A.csv S06 S06_NEW --real      # also --planted
python3 -I experiments/first-word/check.py S19A.csv                         # second program
```

Expect +1.7% for each click, two-sided p .81.

Inputs: S19A, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The files of S06 are those with `Aw` and `p` for the 22 tags of S19A that have calls, version 2 of the archive, pinned in the repository under `experiments/*.sha256`.
