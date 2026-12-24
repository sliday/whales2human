# T-1709 · The accent of a clan across numbers of clicks

[Result](../../theories/current/accent.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Third plan](plan-3.md) · [Fourth plan](plan-4.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Inputs: [S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues), `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, both checked by `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
python3 -I experiments/accent/score.py "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/accent/check.py "$D/S02.csv" "$D/S01.csv"
python3 -I experiments/accent/place.py "$D/S02.csv" "$D/S01.csv"
```

The second test needs openpyxl, SciPy and [S28V](../../SOURCES.md#s28v-caribbean-repertoires):

```sh
curl -fLsS https://ndownloader.figshare.com/files/35056751 -o "$D/S28V.xlsx"
python3 -I experiments/accent/caribbean.py "$D/S28V.xlsx" --planted
python3 -I experiments/accent/caribbean.py "$D/S28V.xlsx" --real
python3 -I experiments/accent/caribbean_check.py "$D/S28V.xlsx"
python3 -I experiments/accent/caribbean_more.py "$D/S28V.xlsx"
```

Expect nine groups and r +0.75 with one-sided p 0.0024 for speed.

The third test uses [S782M](../../SOURCES.md#s782m-mediterranean-dialects):

```sh
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
python3 -I experiments/accent/greece.py "$D/S782M.csv" "$D/S02.csv" "$D/S01.csv" --planted
python3 -I experiments/accent/greece.py "$D/S782M.csv" "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/accent/greece_check.py "$D/S782M.csv"
```

Expect nine units and r −0.01 (−0.14 to +0.12) for speed.

The fourth test uses S02 alone:

```sh
python3 -I experiments/accent/rivals.py "$D/S02.csv" --planted
python3 -I experiments/accent/rivals.py "$D/S02.csv" --real
python3 -I experiments/accent/rivals_check.py "$D/S02.csv"
python3 -I experiments/accent/rivals_more.py "$D/S02.csv"
```

Expect speed r +0.62 (p 0.0010) inside shared types and +0.72 (p 0.0042) between the eras.

The [year-only date sensitivity](date-resolution-result.md) reproduces the across-era all-calls result with the year-only 1992 block included as one indivisible block.

```sh
python3 -I experiments/accent/date-resolution.py "$D/S02.csv"
```

The code-exact pooled cosine is `0.71869622` without 1992 and `0.71741670` with it (p `0.00416667` both); the plan-literal mean of separate Pearson correlations is `0.68406498` and `0.68296198` (p `0.01805556` both). Matched single-day omissions change the pooled cosine by at most `0.00336725` and the plan-literal mean by at most `0.00322247`. The dated clarification in the result explains the distinction.

In the first test expect r +0.75, +0.64 and +0.59 with p 0.0024, 0.0036 and 0.0060 in the Pacific, 74% of clans guessed right against 14%, and r +0.63 for speed off Galápagos alone. Each takes less than a minute. `--planted` gives the sets that were run first. Their column *100%* is the real data, see the plan.

`python3 -I experiments/accent/single_call.py "$D/S02.csv"` was asked for in review. One single call is given to the right clan in 45% of cases (clans equal), 8% for Short.
