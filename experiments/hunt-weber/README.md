# T-1842 · Does the timer of a hunting whale follow Weber's law?

[Result](../../theories/current/hunt-weber.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Each program takes less than a minute.

```sh
python3 -I experiments/hunt-weber/score.py clall.txt ListOfTagsUsed.txt --real      # also --count --planted
python3 -I experiments/hunt-weber/check.py clall.txt
python3 -I experiments/hunt-weber/attack.py clall.txt ListOfTagsUsed.txt
python3 -I experiments/hunt-weber/floor.py clall.txt          # after review: the limits of the gaps let in
```

Expect a slope of 0.86 (0.76 to 0.96), and 1.01 in the second program.
