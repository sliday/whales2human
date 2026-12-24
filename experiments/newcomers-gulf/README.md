# Newcomers in the Gulf of Mexico

[Page](../../theories/failed/newcomer-pace.md), [plan](plan.md). Python 3.11 and numpy, no audio. It reads the tables in [`../gulf-pace`](../gulf-pace). Three minutes:

```sh
cd experiments/newcomers-gulf
python3 join.py count
python3 join.py power
python3 join.py score
python3 after.py
python3 even.py
python3 file_starts.py
python3 recount.py
```

Expect **-0.020 (-0.069 to +0.015)** with every newcomer alike. The second program has 1,759 pairs instead of 1,764, because it drops whales whose times fall twice into one half minute. `file_starts.py` leaves out the 42 newcomers that begin in the first ten minutes of a file, -0.019 (-0.069 to +0.018). No step needs a manual decision.
