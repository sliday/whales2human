# T-2464 · Does the heartbeat of a whale keep its length when the heart slows?

[Result](../../theories/current/fixed-beat.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy, pandas for `honest.py`. Inputs: four files of [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale), for `honest.py` the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture). `rtable.py` reads the R tables as plain data.

```sh
E=experiments/fixed-beat
B="bw180905_53_400hz.rda bw180905_53_elg.rda"
K="corky_400hz.rda corky_ecg.rda"
python3 -I $E/blue.py $B              # blue whale, short against long gaps, also --planted
python3 -I $E/killer.py $K --real     # the vote, also --planted
python3 -I $E/killer_more.py $K       # after the vote: other bands and shares
python3 -I $E/sustained.py $B         # after the vote: two minutes of a faster and a slower heart
python3 -I $E/ringing.py $B           # after the vote: is the later part only ringing
python3 -I $E/honest.py S06           # resting sperm whales and bare tags, why this look says nothing there
python3 -I experiments/fixed-beat/killer_draws.py corky_400hz.rda corky_ecg.rda vote      # after the review: 2,000 draws, wider search. Also 1.5 8, 2 12, 3 20, 5 30
python3 -I experiments/fixed-beat/dives.py bw180905_53_400hz.rda bw180905_53_elg.rda       # after the review: whole dives drawn, both halves of the curve
```

Expect a stretch of 0.996 in `blue.py`, 1.004 in `sustained.py`, and an exponent of +0.24, undecided, in the vote. Each takes less than a minute.
