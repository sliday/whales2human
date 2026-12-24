# T-1920 · Does the gap between searching clicks foretell the next move?

[Result](../../theories/failed/look-ahead.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Each run takes less than two minutes.

```sh
E=experiments/look-ahead
python3 -I $E/score.py clall.txt ListOfTagsUsed.txt --dominica      # where the method was built
python3 -I $E/score.py clall.txt ListOfTagsUsed.txt --real          # the vote, also --count --planted
python3 -I $E/check.py clall.txt ListOfTagsUsed.txt                 # second program, pairs of like moments
python3 -I experiments/look-ahead/no_sonar.py clall.txt ListOfTagsUsed.txt    # after the score: without sonar tags
```

Expect +0.071 off Dominica and −0.003 (p .54) elsewhere.
