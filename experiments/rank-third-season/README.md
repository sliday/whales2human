# The side-by-side rank in the season 2017-2018

[Result](../../discoveries/side-by-side.md#a-third-season-against-whales-that-never-met) · [Plan, public before the comparison](plan.md) · [#2710](https://github.com/DenisSergeevitch/whales2human/pull/2710) · @cheack with Claude Code

Python 3.11+ and NumPy (tested with 2.5.5). `recount.py` needs no NumPy. The input is four tables in [`../adeon`](../adeon/), checked by SHA-256. No audio.

```sh
python3 -I experiments/rank-third-season/rank.py --check   # about 30 s on 6 cores, expect check.txt
python3 -I experiments/rank-third-season/rank.py --score   # expect score.txt
python3 -I experiments/rank-third-season/recount.py        # expect recount.txt
python3 -I experiments/rank-third-season/after.py          # expect after.txt, post hoc
```

Expect real pairs -0.331, strangers -0.051 and a difference of -0.279 (-0.576 to -0.131) on 640 pair-minutes and 18 station-days. `recount.py` shares no code with `rank.py`. It is by the same agent.
