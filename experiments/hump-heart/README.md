# T-2498 · The beat of resting humpback whales

[Result](../../theories/current/hump-heart.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Inputs: a folder with the files `mn*prh.mat` of [S2474H](../../SOURCES.md#s2474h-humpback-tags-of-the-antarctic-peninsula), each from the folder of its tag, checksums in [inputs.sha256](inputs.sha256), and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) for the tags without a whale.

```sh
E=experiments/hump-heart
python3 -I $E/score.py HUMP S06 --real      # the votes, also --count, --bare, --planted
python3 -I $E/stroke.py HUMP S06            # after the vote: a stroke of the tail?
python3 -I $E/check.py HUMP                 # second program
python3 -I $E/thin.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda   # the known heart at 5 samples a second, needs #2476
```

Expect 32 of 56 (57%) and 16 of 56 (29%) in the votes, a beat in 13 of 36 in the second program.
