set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"${PYTHON:-python3}" -IB experiments/id_markcoverage.py ../inputs ../research-id-runoff/experiments
