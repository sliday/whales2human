# T-2494 · Lunges in step: companions against neighbours

[Result](../../theories/current/lunge-together.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Input: a folder with these files of `dataRaw/Bm/` in `dataRaw.zip` of [S2494B](../../SOURCES.md#s2494b-blue-whales-of-the-california-current), checksums in [inputs.sha256](inputs.sha256).

```sh
E=experiments/lunge-together
python3 -I $E/score.py DIR --planted      # power
python3 -I $E/score.py DIR --neighbours   # the vote, also --pair
python3 -I $E/look.py DIR                 # after the vote: inside the pair
python3 -I $E/distance.py DIR             # after the review: the same by distance
python3 -I $E/score.py DIR --windows > windows.txt
python3 -I $E/check.py DIR windows.txt    # second program
python3 -I $E/marks.py DIR                # after the review: counts the marks of calls, no analysis
```

Expect 91% (chance 8%) for the companions, 10% (chance 12%, p .98) for the neighbours. The option `--windows` was added after the vote for the second program.
