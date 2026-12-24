# T-2375 · Reply matching and turn continuation

[Result](../../theories/failed/route-vote.md) · [Local plan](plan.md) · [Scores](result.json)

96 exchanges on three dates. Equal-date continuation 64.4% vs 54.7%, adjusted difference +29.25 points, p=.0186.

An independent sequence reader and direct weighted least squares fit agreed on all counts, the rank of 11, the adjusted estimate and date deletions.

## Reproduce

Run from the root using a clean Python 3.12 environment. The only external
code used for selecting rows is the immutable version from
[T-2368](https://github.com/eugeneasib/whales2human/tree/e197b0e67f6804884c4a94b2b16189eb72c94a2e/experiments/acoustic-compass).
It need not be merged. Review that code before running. The files are
checked before import. Keep downloads outside the repository. No manual
selection. If the T-2368 originals are already present, point D there.

```sh
cd experiments/route-vote
python -m pip install numpy==2.3.5 pandas==2.2.3 scipy==1.17.0 pygeomag==1.1.0 scikit-learn==1.8.0
D=$(mktemp -d)
P=$(mktemp -d)
url=https://raw.githubusercontent.com/eugeneasib/whales2human/e197b0e67f6804884c4a94b2b16189eb72c94a2e/experiments/acoustic-compass
(
  set -e
  cd "$P"
  for f in compass.py download19.py social.py inputs19.csv
  do
    curl -fsSL "$url/$f" -o "$f"
  done
  sha256sum -c - <<'HASH'
5f4c1b5d08c7baa9b9657c77eef969091b91d4c825eb8941f288cc36b47ee95c  compass.py
cc49e7a049da40299b3d1e204608b14452154b32496807b3aa544f6377b2489c  download19.py
42f213cb3c0aac3e8ffe7de0b9acb167722b5259a4d34af6356fc822df93580f  social.py
0fbb9d33f20c25d0c81e16c7e008600e676985035c83fb7e011dd24af6cfd4e3  inputs19.csv
HASH
  python - "$D" <<'PY'
import csv, sys, download19
from pathlib import Path
download19.folder = Path(sys.argv[1])
with open("inputs19.csv") as f:
    for row in csv.DictReader(f):
        if row["filename"] not in ("Supplement_data.csv", "ap.csv.gz"):
            download19.fetch(row)
PY
) || exit 1
export PYTHONPATH="$P" OPENBLAS_NUM_THREADS=1
python score.py "$D"
python check.py "$D"
```

Compare with [result.json](result.json). Allow floating point rounding.
The check uses the same recordings. It cannot provide biological replication.

## Data and limits

- [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica
  Sperm Whale Project. Maor Assayag, Shane Gero, Orr Paradise and Roee
  Diamant [retagged the codas](https://doi.org/10.1080/09524622.2026.2684665).
  Use the annotated times and intervals. No separate dataset licence
  identified. No raw annotations included.
- [S06](../../SOURCES.md#s06-depth-and-posture) v2. Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen, [movement archive](https://doi.org/10.17632/msvscjgtfp.2),
  2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  We derive window summaries locally. Follow [T-1613](../../discoveries/compass-repair.md)
  for compass exclusions.
- [T-686](../../SOURCES.md#t-686-context-sources) by @yes-i-like-pina-coladas.
  Use retag_context.csv for coverage, movement and duplicate warnings.
  [Matching rules](../galapagos-ocean/extensions/DOMINICA.md#matching-rules).
  The pinned [input list](https://github.com/eugeneasib/whales2human/blob/e197b0e67f6804884c4a94b2b16189eb72c94a2e/experiments/acoustic-compass/inputs19.csv)
  gives the exact files and hashes. The 19 PRH files follow the
  within-tag time convention. The 635 parent codas span ten deployments,
  nine deployment dates and eight wearer labels. Neither repeated tags
  nor adjacent calls represent independent encounters.
