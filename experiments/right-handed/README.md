# T-1838 · By which side do sperm whales roll over?

[Result](../../theories/current/left-roll.md) · [Plan](plan.md) · [Second plan, a crooked body](plan-2.md) · [Third plan, the catch](plan-3.md) · [Fourth plan, unwinding](plan-4.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy, for the figure Matplotlib. Inputs: a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture) and a second one with `sw15_061a`, `sw15_061c` and `sw16_115a` of the same (one folder split in two is fine).

```sh
E=experiments/right-handed
python3 -I $E/score.py S06 S06_NEW --real       # also --count and --planted
python3 -I $E/check.py S06 S06_NEW
python3 -I $E/attack.py S06 S06_NEW             # limits, zero, full turns, depth
python3 -I $E/side.py S06                       # which side is positive
python3 -I $E/place.py S06 S06_NEW              # where the tag sat
python3 -I $E/more.py S06 S06_NEW
python3 -I $E/mirrored.py S06 S06_NEW          # after review: three tags with a turned axis
python3 -I $E/circle.py S06 S06_NEW            # second plan, and circle_check.py
python3 -I $E/catch.py S06 S06_NEW clall.txt --real   # third plan, and catch_check.py
python3 -I $E/catch_why.py S06 S06_NEW clall.txt      # why those two disagree
python3 -I $E/unwind.py S06 S06_NEW --real           # fourth plan, and unwind_check.py
python3 -I $E/figure.py S06 S06_NEW side.png
```

"Positive" in the output is the left side of the whale. Expect 62.3% over 1,769 rolls (p 0.0001) and 62.0% in the second program.
