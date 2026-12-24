# T-1829 · The beat of a sleeping whale at the turn from head down to head up

[Result](../../theories/current/heart-turn.md) · [Plan](plan.md) · [Saved output](results/) · [Second plan, waking](../heart-wake/README.md)

Python 3.11 or newer with NumPy and SciPy, for the figure Matplotlib. Input: a folder with the 2014 and 2015 tag files of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
python3 -I experiments/heart-turn/score.py S06 --real        # also --planted
python3 -I experiments/heart-turn/check.py S06               # about two minutes
python3 -I experiments/heart-turn/course.py S06
python3 -I experiments/heart-turn/swing.py S06
python3 -I experiments/heart-turn/false_turns.py S06
python3 -I experiments/heart-turn/units.py S06              # after review: whales as units
# an independent check with its own programs: referee/README.md
python3 -I experiments/heart-turn/figure.py S06 turn.png
```

Expect +8.7% at the turn, +11.4% against rests without a turn, and +12.7% in the second program.
