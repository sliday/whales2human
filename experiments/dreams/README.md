# T-1817 · Do sleeping sperm whales jolt as dreamers do?

[Result](../../theories/failed/dreams.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Input: a folder with the 2014 and 2015 tag files of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
python3 -I experiments/dreams/score.py S06 --real      # also --count and --planted
python3 -I experiments/dreams/check.py S06
python3 -I experiments/dreams/attack.py S06            # settling
python3 -I experiments/dreams/leave.py S06             # whale by whale
python3 -I experiments/dreams/flip.py S06              # time or pose
```

Expect 74 jolts at a mean place of .374 (p 0.9993 for late) and .368 in the second program.
