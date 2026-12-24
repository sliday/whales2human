# T-1773 · The heart of a sleeping sperm whale

[Result](../../theories/current/sleeping-heart.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and, for `after.py`, pandas. Input: a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture), for `after.py` also the table of [S19A](../../SOURCES.md#s19a-retagged-deployment).

```sh
python3 -I experiments/sleeping-heart/score.py "$D/S06" --developed
python3 -I experiments/sleeping-heart/score.py "$D/S06" --real
python3 -I experiments/sleeping-heart/check.py "$D/S06"
python3 -I experiments/sleeping-heart/after.py "$D/S06" "$D/S19A.csv"
```

`--developed` runs on the one tag that shaped the method, `--real` on the seven held out. Expect a beat in 28 of 28 rests, a fixed shape in 24, p 0.0001 for rates by tag, and no climb through a rest (p 0.3438). The second program finds a beat in 19 of 28 and agrees within one a minute in 24. `after.py` was written after the score: awake against asleep, compass, size. The longest takes about a minute.

`results/heart.png` is drawn from our own derived numbers: strength of the filtered push in the calmest 40 s of one rest, and the rate of every rest.

## Without the whale, and in glides

[Second plan](plan-2.md). Also needs `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).

```sh
python3 -I experiments/sleeping-heart/offwhale.py "$D/S06" "$D/clall.txt" --real
python3 -I experiments/sleeping-heart/offwhale_check.py "$D/S06"
python3 -I experiments/sleeping-heart/rising.py "$D/S06" "$D/clall.txt" "$D/S19A.csv"
```

Expect 2 beats in 89 windows off the whale (2 of 68 in the second program) and 22 of 27 glides with a beat. `rising.py` was written after that score: 13.8 a minute in the upper and 10.9 in the lower third of 14 glides.

[Third plan](plan-3.md): `python3 -I experiments/sleeping-heart/new.py DIR "$D/clall.txt"` runs everything on tags in `DIR` that were not used before. On `sw15_061a`, `sw15_061c` and `sw16_115a` it finds no rest and no glide. It is meant for tags of other teams.

`python3 -I experiments/sleeping-heart/rivals.py "$D/S06" "$D/clall.txt"` was written after an independent check: random phases as chance level (28 of 28 rests, 22 of 27 glides) and the stroke rate of each tag against its beat.

`python3 -I experiments/sleeping-heart/gusts.py "$D/S06"` is **withdrawn as a test**: it passes on every tag without a whale. It is kept for the record. `results/gusts.txt` was made in three runs, with the tags 114a 078b 085a, then 090a 090b, then 100a 100b, each with its own start of the random numbers.

In its place, both after the score: `shape_off.py "$D/S06"` compares three kinds of copies on tags off the whale and at rest (6 of 89 windows against 80 of 100), and `shape_rests.py "$D/S06"` takes the 28 long rests (25) and 13 whole stretches off the whale (4). Give single tags after the folder to run them side by side, about five minutes in all.

[results/beat_times.csv](results/beat_times.csv) lists the pushes of the clearest two minutes of a rest on five tags, in seconds since tag on, for anyone who has the original sound. They come from the envelope of `score.py` (peaks at least 60% of the period apart). Single times can be off by some tenths of a second.

[Fourth plan](plan-4.md): `new.py` on a folder with 14_106b, 15_085a and 15_090a, output in `results/short.txt`. A beat in 6 of 6 short rests.

`python3 -I experiments/sleeping-heart/blind.py "$D/S06"` shows that the planned band could not have seen a beat in a floating tag (sleep added to it is found in 2 of 89 windows) and that 1.5 to 4.6 Hz can (47%, with none found off the whale).

[Fifth plan](plan-5.md): `jolt.py "$D/S06" --real` (+2.6%, p 0.1822) and `jolt_check.py "$D/S06"` (−4.6%). They disagree, undecided.
