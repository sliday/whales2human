# T-1900 · Do sleeping sperm whales turn by one side?

[Result](../../theories/failed/sleep-spin.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Input: the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture). Each program takes some seconds.

```sh
python3 -I experiments/sleep-spin/score.py S06 --real
python3 -I experiments/sleep-spin/check.py S06          # second program, rests of one tag, lean of the tag
python3 -I experiments/sleep-spin/power.py S06          # after the score
```

Expect −0.7 degrees a minute, 4 of 8 tags plus, p .797.
