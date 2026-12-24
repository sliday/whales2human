# The shared depth with every day alike

[Plan](plan.md), public before the score · [Page](../../discoveries/shared-depth.md#every-day-alike) · [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713)

From the repository root, Python 3.11 or later, no audio or downloads. `depth.py` needs numpy (2.5.5 used), `recount.py` nothing:

```sh
python3 -I experiments/depth-equal-days/depth.py --check
python3 -I experiments/depth-equal-days/depth.py --score
python3 -I experiments/depth-equal-days/recount.py
```

Each takes seconds. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt). Expect +0.290 (+0.130 to +0.443) on 87 days. `recount.py` was written after the score: its first block counts the same rows again without numpy, the rest are checks chosen afterwards.
