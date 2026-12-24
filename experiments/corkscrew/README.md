# T-1845 · Do sperm whales spin to the left on the way down and up?

[Result](../../theories/failed/corkscrew.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Inputs as in #1838: a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture) and one with `sw15_061a`, `sw15_061c` and `sw16_115a`.

```sh
python3 -I experiments/corkscrew/score.py S06 S06_NEW --real      # also --count
python3 -I experiments/corkscrew/check.py S06 S06_NEW
python3 -I experiments/corkscrew/share.py S06 S06_NEW
```

Expect +0.24 turns on the way down (p 0.1061) and +0.01 on the way up (p 0.8398).
