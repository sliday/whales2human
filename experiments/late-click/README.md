# T-1767 · A late click before a pause

[Result](../../theories/current/late-click.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. `check.py` needs only the standard library. Inputs: `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), checksum in `score.py`.

```sh
python3 -I experiments/late-click/score.py "$D/clall.txt" "$D/ListOfTagsUsed.txt" --real
python3 -I experiments/late-click/check.py "$D/clall.txt"
python3 -I experiments/late-click/curve.py "$D/clall.txt" "$D/ListOfTagsUsed.txt"
python3 -I experiments/late-click/after.py "$D/clall.txt" "$D/ListOfTagsUsed.txt"
```

The first plan says ten usual gaps behind a click, the programs ask for 21. Expect 148 tags, area .713 to .733 (+0.019, −0.002 to +0.039) and a median ratio of 3.9 in the second program. `curve.py` (chance of a pause by size of the delay) and `after.py` (delay against the whale's own jitter) were written after the score. Each takes 10 to 20 seconds.

## New whales

[Second plan](plan-2.md). Three open files, checksums in `species.py`, sources in [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c).

```sh
curl -fLsS https://zenodo.org/api/records/3981161/files/sw17_196a_data.mat/content -o "$D/sw17.mat"
curl -fLsS https://zenodo.org/api/records/4992260/files/Grampus_griseus_pulsed_sound_discrimination.xlsx/content -o "$D/risso.xlsx"
curl -fLsS https://zenodo.org/api/records/6536875/files/mb_data.zip/content -o "$D/mb.zip"
python3 -I experiments/late-click/species.py "$D/sw17.mat" "$D/risso.xlsx" "$D/mb.zip" --real "$D/clall.txt"
python3 -I experiments/late-click/species_check.py "$D/sw17.mat" "$D/risso.xlsx" "$D/mb.zip"
```

Expect 5.71 times (4.16 to 8.02) for the new sperm whale, 1.77 (0.93 to 3.40) for nine dolphins. After the score one fix was made: dolphin tag 14 was meant to be left out, but the program looked for an exact copy of tag 13 and missed one with 60 more rows. With it the dolphins stood at 1.74 (1.00 to 3.07), which is undecided as well.

## Movement before a pause

[Third plan](plan-3.md). `clall.txt` and a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture), sw15_090c included.

```sh
python3 -I experiments/late-click/move.py "$D/clall.txt" "$D/S06" --real
python3 -I experiments/late-click/move_check.py "$D/clall.txt" "$D/S06"
python3 -I experiments/late-click/kinds.py "$D/clall.txt"
```

Expect +3.3% (−0.6 to +7.5) for turning and +7.9% (+4.5 to +12.4) for jerk, and +2.9 points in the second program. `kinds.py` was written after the score and compares pauses after late and after even clicks.

## Two kinds of pause at the bottom

[Fourth plan](plan-4.md), same files.

```sh
python3 -I experiments/late-click/bottom.py "$D/clall.txt" "$D/ListOfTagsUsed.txt" "$D/S06" --real
python3 -I experiments/late-click/bottom_check.py "$D/clall.txt" "$D/S06"
```

Expect −11.6% (−16.4 to −5.6) for turning and +13.1% (+7.1 to +20.6) for the length of the series, −12.3% and +14.5% in the second program.

## Air and depth

[Fifth plan](plan-5.md).

```sh
python3 -I experiments/late-click/air.py "$D/clall.txt" "$D/ListOfTagsUsed.txt" --real
python3 -I experiments/late-click/air_check.py "$D/clall.txt"
python3 -I experiments/late-click/air_after.py "$D/clall.txt" "$D/ListOfTagsUsed.txt"
```

Expect −0.308, −0.183 and a difference of −0.125 (−0.353 to −0.021). `air_after.py` was written after the score. It shows that the difference comes from the phase of the dive: +0.16 at the bottom.
