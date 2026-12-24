# T-1762 · Rhythms of three oceans

[Result](../../theories/current/rhythm-universals.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and openpyxl. Inputs: [S02](../../SOURCES.md#s02-pacific-codas), [S28V](../../SOURCES.md#s28v-caribbean-repertoires) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects), checksums in `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://ndownloader.figshare.com/files/35056751 -o "$D/S28V.xlsx"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
python3 -I experiments/rhythm-universals/score.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv" --real
python3 -I experiments/rhythm-universals/check.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
```

`--planted` shows what the test can find, `--count` the numbers of calls. Written after the score, same three files: `after.py` (one clan, pair of seas or number of clicks at a time) and `profile.py` (outline against separate rhythms). The score takes about two minutes on eight cores, the others less than one.

Expect closeness −4.071 against −5.195 and −4.342 for all calls, −4.123 against −5.188 and −4.328 without lost clicks, each with p 0.00025. The second program gives 0.821 against 0.445 with p 0.00005.

## Hunting clicks

[Second plan](plan-2.md). `clall.txt` and `ListOfTagsUsed.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), checksum in `series.py`.

```sh
python3 -I experiments/rhythm-universals/series.py "$D/clall.txt" "$D/ListOfTagsUsed.txt" --real
python3 -I experiments/rhythm-universals/series_check.py "$D/clall.txt"
python3 -I experiments/rhythm-universals/series_after.py "$D/clall.txt"
```

Expect 148 tags, 31,612 series and +6.2% (+5.4 to +7.0), 72.8% against 47.9% in the second program. `series_after.py` was written after the score and shows the last gaps one by one.

`python3 -I experiments/rhythm-universals/by_length.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"` prints the share for every group and length with counts, and the three ways to combine lengths. It was asked for in review.

## Year-block sensitivity

[Plan](year-balance-plan.md) · [Result](../../theories/current/rhythm-universals.md#pacific-year-block-sensitivity) · [saved annual aggregates](results/year-balance.txt) · [independent check](year_balance_check.py) · PR [#2059](https://github.com/DenisSergeevitch/whales2human/pull/2059).

Use the pinned S02 version 2 CSV from [SOURCES.md](../../SOURCES.md#s02-pacific-codas). The scripts verify its SHA-256 and use only the standard library. No source rows are saved. From the repository root:

```sh
python3 -I experiments/rhythm-universals/year_balance.py "$D/S02/pacific_coda_data.csv"
python3 -I experiments/rhythm-universals/year_balance_check.py "$D/S02/pacific_coda_data.csv"
```

The primary output reports the exact date-balanced reference, equal-year contrast, all annual values, leave-one-year-out range and the smallest adversarial deletion reaching chance with at least two years retained. It also prints exact-tie, year-only-date and `year`-field mismatch sensitivities. The independent program reconstructs source rows separately, checks the deletion bound and exhaustively compares every two-year remainder, including its coda counts. Among two-year remnants only the eight-click pair 1978 (one coda) and 2014 (41) reaches chance; the `18/20` count is therefore a one-coda edge, not an ecological breakpoint. Run with the verified S02 v2 file, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
