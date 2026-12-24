#!/bin/sh
# From the repository root, with two external directories as arguments.
set -eu
input=${1:?input directory}
output=${2:?output directory}
mkdir -p "$output"
export OPENBLAS_NUM_THREADS=1
for step in pairs mix recount array challenge buoys transfer_check
do
    case "$step" in
        challenge) name=stress ;;
        transfer_check) name=transfer ;;
        *) name=$step ;;
    esac
    python3 -I "experiments/receiver-overlap/$step.py" "$input" "$output" > "$output/$name.txt"
    printf 'Finished %s\n' "$step"
done
