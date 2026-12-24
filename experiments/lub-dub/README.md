# T-2439 · Has the push of a resting sperm whale the shape of a heartbeat?

[Result](../../theories/failed/heart-shape.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Inputs: the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) and two files of [S2439B](../../SOURCES.md#s2439b-heart-of-a-blue-whale).

```sh
E=experiments/lub-dub
python3 -I $E/score.py S06 --real                                          # the votes, --developed for sw15_078a, --bare for tags off the whale
python3 -I $E/subsets.py S06                                               # after the review: without FORK, without a date scored before
python3 -I $E/gaps.py S06                                                  # after the score: length of the push and the gap to the next
python3 -I $E/gaps_bare.py S06                                             # the control for it: tags without a whale
python3 -I $E/blue.py bw180905_53_400hz.rda bw180905_53_elg.rda            # a known heart, read from movement
```

Expect p .0547, 1.0 and .47 in the votes, a slope of −0.01 in `gaps.py`, +0.16 in `gaps_bare.py`, and 2.78, 2.64 and 2.24 s for the blue whale. Each takes less than a minute.
