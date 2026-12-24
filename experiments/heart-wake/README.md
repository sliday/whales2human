# T-1829 · Does the beat of a sleeping whale rise before it wakes?

[Result](../../theories/current/heart-turn.md#does-the-beat-foretell-waking-undecided) · [Plan](plan.md) · [Saved output](results/)

```sh
python3 -I experiments/heart-wake/wake.py S06            # times of waking, no beat is read
python3 -I experiments/heart-wake/score.py S06 --real    # also --planted
python3 -I experiments/heart-wake/check.py S06
```

Expect +1.6% (−0.5 to +3.7), one-sided p 0.0754, and +2.6% in the second program.
