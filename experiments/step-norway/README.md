# T-2002 · The step from click to click, tested on males off Norway

[Result](../../theories/current/step-norway.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Input: `Supplement_data.csv` of [S299R](../../SOURCES.md#s299r-regular-search-trains), SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.

```sh
E=experiments/step-norway
python3 -I $E/before_sonar.py Supplement_data.csv BEFORE.csv   # rows before the first sonar of each tag, as the plan asks
python3 -I $E/score.py BEFORE.csv --real      # the vote, a minute, also --planted
python3 -I $E/check.py Supplement_data.csv             # second program
python3 -I $E/attack.py Supplement_data.csv            # attempts to break it, two minutes
python3 -I $E/speed.py Supplement_data.csv --real      # second plan: does the turning follow the speed
python3 -I $E/coarse.py clall_dominica.txt S06 S06_NEW                 # the trial on Dominica, run before the plan
python3 -I $E/coarse_tags.py clall_dominica.txt S06 S06_NEW            # after review: the same tag by tag, and with other choices
python3 -I $E/size.py Supplement_data.csv clall_dominica.txt S06 S06_NEW    # the size of the step in both seas
python3 -I $E/speed_check.py Supplement_data.csv       # second program for it, also --few
```

Expect −0.64 (p .002) in the vote and −0.45 (p .0015) with `--all`, outputs in `results/before-sonar`. All programs take either table. On the full table, which holds time after sonar, expect −0.86 (p .0005). Three tags whose heading is the course over ground are left out. With `--all` they are in, as in the frozen score: −0.59 (p .0005), and 52.9% (p .22) in the second program.
