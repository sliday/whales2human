# Independent check of T-1829

Programs and output of a second AI agent. It had the raw files, the times of the rests and the question, and not our code, plan or numbers. Only local paths were replaced. Its summary is on the [result page](../../../theories/current/heart-turn.md#an-independent-check-from-the-raw-data).

Run inside this folder, `S06` is the folder with the tag files of [S06](../../../SOURCES.md#s06-depth-and-posture). NumPy, SciPy and Matplotlib.

```sh
export S06=/path/to/S06
python3 q1.py        # rate before and after the turn
python3 plac.py      # false turns
python3 stepfit.py   # a step beside a smooth trend
python3 lock.py      # sway at half the beat, with the rank r of .79 for one axis
python3 wave2.py     # shape of the push
python3 sim.py 1     # planted beats, also 2 and 3
```

`lf.py`, `lf2.py`, `pol.py`, `robust.py` and `misc.py` hold the further tests. Each takes from seconds to minutes.
