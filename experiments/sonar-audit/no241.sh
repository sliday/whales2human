#!/bin/sh
# no241.sh clall.txt outdir : refit four merged programs without the exposed pair 241a/b. Run from the repository root.
set -e
F=$1; T=$2; mkdir -p "$T"
cp experiments/coda_1141.py experiments/coda_1147.py experiments/coda_1191.py experiments/coda_1202.py "$T/"
for p in 1141 1147; do sed "/'sw19_241': ('ab',423011),/d" experiments/coda_$p.py > "$T/coda_$p.py"; done
for p in 1141 1147 1191 1202; do python -W ignore -B "$T/coda_$p.py" "$F" > "$T/$p.txt"; done
grep "^panel base comparison none" "$T/1141.txt"
grep "^panel base warn none" "$T/1147.txt"
grep "^mean 0" "$T/1191.txt"
grep "^summary future" "$T/1202.txt"
# T-1445 needs a folder with clall.txt and Supplementary_data.Rdata (S160W) and the library rdata: no241.sh clall.txt outdir folder
if [ -n "$3" ]; then
  python - "$T" <<'P'
import sys
s = open("experiments/stay-for-food/recount.py").read()
pair = '\n         "sw19_241": {"a": 1567067565.2, "b": 1567071795.2},'
assert s.count(pair) == 1
open(sys.argv[1] + "/sff.py", "w").write(s.replace(pair, "\n        ").replace('ind.startswith("sw19_241")', "False"))
P
  python -W ignore -B "$T/sff.py" "$3"
fi
