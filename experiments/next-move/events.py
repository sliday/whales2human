"""After the review: departures and turns counted once per whale and time. python events.py S06"""
import sys, json
import next_move as m, numpy as np; from pathlib import Path
model=json.loads((Path(__file__).parent/"model.json").read_text()); S=m.dominica(sys.argv[1])
for kind in ("leave","turn"):
    T=m.table(S,model,kind); e={(r["pair"][0],round(float(t))) for r in T for t,y in zip(r["t"],r["y"]) if y}
    print(kind,"different events",len(e),{w:sum(x[0]==w for x in e) for w in sorted({x[0] for x in e})})
