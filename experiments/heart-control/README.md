# T-2476 · Would the method of T-1773 find a proven heart?

[Result](../../theories/current/heart-control.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Inputs: three files of [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale), for `attack.py` also the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture). The method is called from [sleeping-heart/score.py](../sleeping-heart/score.py) and not copied.

```sh
E=experiments/heart-control
B="bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda"
python3 -I $E/score.py $B --real      # the vote, --truth for the true rates alone
python3 -I $E/attack.py $B S06        # after the vote: luck, size of the push, noise
python3 -I $E/course.py $B S06        # after the vote: the rate through a breath hold, a point against
python3 -I $E/threshold.py $B         # after the vote: other thresholds for the peaks of the true rate
```

Expect 33 of 41 within 10%. Each takes about a minute.
