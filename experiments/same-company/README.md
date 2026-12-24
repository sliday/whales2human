# T-1813 · Does a call keep the same company in different clans?

[Result](../../theories/failed/same-company.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Input: the Pacific table of [S02](../../SOURCES.md#s02-pacific-codas).

```sh
python3 -I experiments/same-company/score.py S02.csv --real      # also --count --planted, and --per=1 or 3
python3 -I experiments/same-company/check.py S02.csv
python3 -I experiments/same-company/attack.py S02.csv --per=2    # what the agreement is made of
python3 -I experiments/same-company/like.py S02.csv
python3 -I experiments/same-company/per_clan.py S02.csv --per=2  # after review
```

Expect +0.231 as heard and +0.077 with likeness out (p 0.0100), and −0.028 for kinds two or more clicks apart.
