set -eu
"${PYTHON:-python3}" -IB experiments/id_markrescue.py ../inputs \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv \
  experiments/id-markatlas-inventory.csv
