set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"${PYTHON:-python3}" -IB experiments/id_markdays.py ../inputs ../research-id-runoff/experiments \
  ../research-id-markambiguity/experiments/id-markvote-queries.csv \
  experiments/id-markcoverage-queries.csv
