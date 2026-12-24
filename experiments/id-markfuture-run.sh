set -eu
"${PYTHON:-python3}" -IB experiments/id_markfuture.py \
  ../research-id-pcmfolds/experiments/id-pcmfolds-edges.csv \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv
