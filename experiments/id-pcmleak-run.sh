set -eu
"${PYTHON:-python3}" -IB experiments/id_pcmleak.py ../inputs \
  experiments/id-pcmleak-runs.csv \
  ../research-id-runoff/experiments/id-runoffmask-decisions.csv
