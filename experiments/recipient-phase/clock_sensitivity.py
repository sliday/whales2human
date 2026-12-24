"""Post-hoc 078c skipped-clock sensitivity; does not change the frozen primary."""
import csv, hashlib, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "behaviour-labels"))
import labels
folder, retag = Path(sys.argv[1]), Path(sys.argv[2])
if hashlib.sha256(retag.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise ValueError("retag.csv SHA-256 does not match pinned S19A input")
rows = [r for r in csv.DictReader(retag.open(encoding="utf-8-sig", newline=""))
        if r["Tag"] == "sw078c" and r["Focal"] == "0.0" and float(r["TsTo"]) >= 16346]
raw, fs = labels.read(folder, "sw15_078c")
full = labels.method_a(labels.clean("sw15_078c", raw, fs))["phase"]
on = int(labels.TAGS["sw15_078c"]["on_whale_s"])
for row in rows:
    t = float(row["TsTo"])
    k = math.floor(t) - on
    prefix = labels.method_a(labels.clean("sw15_078c", raw, fs, until=math.floor(t)))["phase"]
    print(row["codaNUM2018"], f"{t:.4f}", labels.PHASE[int(full[k-1])], labels.PHASE[int(prefix[k-1])])
print("post-step Focal=0 events", len(rows))
