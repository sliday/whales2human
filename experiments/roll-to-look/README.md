# T-1993 · Do sperm whales lie on a side to look sideways?

[Result](../../theories/current/roll-to-look.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Inputs: the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders, and for the comparison the killer whale tags of [S1850K](../../SOURCES.md#s1850k-killer-whale-tags) reduced to 5 Hz by `experiments/orca-side`. Each run takes up to a minute.

```sh
E=experiments/roll-to-look
python3 -I $E/score.py S06 S06_NEW --real                 # the votes, --fast with fast rolling too, --tilt 10 0 with axes tilted
python3 -I $E/bands.py S06 S06_NEW                        # after review: vote 1 by roll
python3 -I $E/orca_bands.py ORCA_DIR                      # after review: the same split for killer whales
python3 -I $E/check.py S06 S06_NEW                        # second program
python3 -I $E/attack.py S06 S06_NEW ORCA_DIR              # killer whales
python3 -I $E/attack.py --rock S06 S06_NEW                # swing of the nose and side
```

Expect 59% and x1.29 in the votes, and 60% and x1.35 in the second program.
