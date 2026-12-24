# T-1616 · Loudness of a whale's own calls

[Result](../../theories/current/louder.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Third plan](plan-3.md) · [Saved output](results/)

The [stereo sensitivity audit](stereo-sensitivity-plan.md) reuses the 218 mapped sw061b stereo codas from S07/S19A. It reports channel-only levels and an imposed ±10 ms channel-2 timing sensitivity. The [aggregate JSON](results/stereo-sensitivity.json) contains only derived summaries. From the repository root, verify the 218 WAVs against the existing [S07 manifest](../stereo-caller-label.sha256), then run the scorer and checker.

```sh
awk '$2 ~ /^S07\/[0-9]+\.wav$/ && $2 != "S07/1390.wav" { sub(/^S07\//, "", $2); print $1 "  " $2 }' \
    experiments/stereo-caller-label.sha256 | (cd "$S07_DIR" && sha256sum --strict -c -)
python3 -I experiments/louder/stereo_level_sensitivity.py "$S19A_CSV" "$S07_DIR" "$PRIVATE_OUT_DIR"
python3 -I experiments/louder/stereo_level_sensitivity_check.py "$PRIVATE_OUT_DIR"
```

The scorer requires NumPy, SciPy and pandas and checks the S19A SHA-256 before loading the table. It computes the 10,000-rotation interval and two-sided p-value for tail and peak contrasts for the three fixed variants and all 81 offsets. Each variant includes eligibility, exclusion and company/alone counts. The checker uses the private derived per-coda table to recount the tail contrasts and coverage. It also independently computes the primary pooled interval and p-value with the same `numpy.default_rng(1)` draw stream, then checks Monte Carlo sensitivity with a different seed (tolerances 0.20 dB and .03). S19A terms remain unclear, so the public output is limited to aggregate JSON.

The dated post-review note in the plan specifies the peak window, per-click dB median, audio clock origin, shift direction and coda eligibility used by the scorer. The [result page](../../theories/current/louder.md#stereo-measurement-sensitivity) records how the original estimates and the independent plan replay compare.

Python 3.11 or newer with NumPy, SciPy, pandas, xlrd and soundfile. `check.py` needs only the standard library. Inputs, all outside the checkout:

- the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and a folder with clips 1204 to 1422 of [S07](../../SOURCES.md#s07-wham-clips),
- a folder `PILOT` with sheets and sound of [S04](../../SOURCES.md#s04-may-recordings): sw140a 2, 3, 15 and 16, sw140b 19 and 21, sw143a 1 to 9,
- a folder `NEW` with sw140b 11, 12, 13, 14, 25, 26 and 27.

The digests of the S04 files are in [inputs.sha256](../inputs.sha256), [may-audio.sha256](../may-audio.sha256) and [sensor-shape.sha256](../sensor-shape.sha256).

```sh
python3 -I experiments/louder/measure.py "$D/S19A.csv" "$D/S07" "$D/PILOT" "$D/pilot.csv"
python3 -I experiments/louder/score.py "$D/pilot.csv" --planted
python3 -I experiments/louder/score.py "$D/pilot.csv" --real
python3 -I experiments/louder/check.py "$D/pilot.csv"
python3 -I experiments/louder/measure.py "$D/S19A.csv" - "$D/NEW" "$D/new.csv"
python3 -I experiments/louder/score.py "$D/new.csv" --real
```

The third plan needs only the table of codas off Hawaii, which is in this repository:

```sh
python3 -I experiments/louder/hawaii.py experiments/hawaii-codas.csv --planted
python3 -I experiments/louder/hawaii.py experiments/hawaii-codas.csv --real
python3 -I experiments/louder/hawaii_check.py experiments/hawaii-codas.csv
```

It gives +0.11 dB with one-sided p 0.4574, in less than a minute.

**Calls credited to two whales.** `double.py` finds the nine codas that the sheets of sw140a and sw140b both give to their own wearer and leaves both copies out. The page uses these figures (`results/double/`):

```sh
python3 -I experiments/louder/double.py "$D/PILOT" "$D/pilot.csv" "$D/pilot-once.csv"
python3 -I experiments/louder/score.py "$D/pilot-once.csv" --real
python3 -I experiments/louder/check.py "$D/pilot-once.csv"
```

Expect 18 copies and +1.07 dB with p 0.2701 in the pilot, +1.15 dB with p 0.2558 together. `--as-others` keeps them as calls of another whale.

For all together join the two tables under one header. The tables of levels are not published, because they hold call times of S04, whose terms are not stated. Ours have SHA-256 `3193ffca7a79c1dca62e92f7ca0e624d3f2aee05b884a8489c5276bdbb25f21f` (pilot) and `602be13b942f60ea5fe6722cb4173532c41e64a43e16f5338a56691c519020c6` (new).

Before that correction expect +1.31 dB with p 0.2005 in the pilot and +0.57 dB with one-sided p 0.3727 on the new files. Measuring takes a few seconds and each score one to two minutes.
