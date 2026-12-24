# T-1685 · Contrast or style between the calls of one clan

[Result](../../theories/current/contrast.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` needs only the standard library. Input: [S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, checked by `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
python3 -I experiments/contrast/score.py "$D/S02.csv" --planted
python3 -I experiments/contrast/score.py "$D/S02.csv" --real
python3 -I experiments/contrast/check.py "$D/S02.csv"
python3 -I experiments/contrast/merge.py "$D/S02.csv"
```

`python3 -I experiments/contrast/chains.py "$D/S02.csv"` checks the mixing of the shuffle and gives confidence intervals over clans. It was written in review. Expect a potential scale reduction near 1, x0.880, and x0.70 to x1.10 and x0.82 to x0.95.

The ranges printed by the other programs are shuffle bands and no confidence intervals. Expect x0.88 (0.85 to 0.92) with p 0.0002 on 188 pairs, x0.88 with p 0.0170 in the second program, and x0.96 with p 0.0065 when types closer than 0.40 are joined. `merge.py` was written after the score. Each takes less than half a minute.


## Area/year conditional follow-up · [#2313](https://github.com/DenisSergeevitch/whales2human/pull/2313)

[Plan and dated clarification](area_year_plan.md) · [result](results/area_year.txt) · [theory](../../theories/current/contrast.md#areayear-conditional-follow-up). The original S02 table has SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The primary program needs Python 3.11+ and NumPy; the independent check uses the standard library. Keep the input outside the repository. No source rows are required in this tree.

```sh
python -I experiments/contrast/area_year.py "$D/S02.csv"
python -I experiments/contrast/area_year_check.py "$D/S02.csv"
```

The pinned runs retain 22,793 rows in 293 blocks (101 exchangeable), with 44 estimable clan × click-count cells. The primary 20,000-draw result is ratio 1.03528674, `p = 0.00909955`; the independent 5,000-draw result is 1.03508993, `p = 0.00879824`. Both print every clan × click-count eligibility/term count and same-draw omission diagnostics. This is an exploratory conditional comparison on the reused S02 catalogue.

### Post-score cap sensitivity

[Review comparison and results](results/area_year.txt). Use the same pinned CSV. The primary replay needs NumPy and the separate check needs only the standard library. Tested on Python 3.11.9 and NumPy 1.26.4.

~~~sh
python -I -X utf8 experiments/contrast/area_year_caps.py "$D/S02.csv"
python -I -X utf8 experiments/contrast/area_year_caps_check.py "$D/S02.csv"
~~~

Expect 194 observed used types and 188 nearest terms. The two capped ratios are 0.9087 and 0.9442 (separate calculation 0.9094 and 0.9446). Both cap methods average about 184.3 selected entries because some cells fall below quota in every draw.
