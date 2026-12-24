"""Read clall.txt once, keep the nine tags of the four near dates, write clicks.npz next to this file (file order kept)."""
import hashlib, os, sys
import numpy as np
TAGS = ["sw03_253a", "sw03_253b", "sw03_253c", "sw18_140a", "sw18_140b", "sw19_241a", "sw19_241b", "sw21_215a", "sw21_215b"]
want = {t.encode(): ([], []) for t in TAGS}
h, names, bad = hashlib.sha256(), {}, 0
with open(os.path.join(sys.argv[1], "S429C", "clall.txt"), "rb") as f:
    h.update(f.readline())
    for line in f:
        h.update(line)
        p = line.split()
        tag = p[2].strip(b'"')
        names[tag] = names.get(tag, 0) + 1
        if tag in want:
            t, z = p[1], p[3]
            if t == b"NA" or z == b"NA":
                bad += 1
            want[tag][0].append(float("nan") if t == b"NA" else float(t))
            want[tag][1].append(float("nan") if z == b"NA" else float(z))
print("sha256", h.hexdigest(), "tags", len(names), "clicks", sum(names.values()), "NA in kept rows", bad)
out = {}
for tag, (t, z) in want.items():
    k = tag.decode()
    t, z = np.array(t), np.array(z)
    out[k + "_t"], out[k + "_z"] = t, z
    d = np.diff(t)
    print(k, "n", len(t), "t", np.nanmin(t), np.nanmax(t), "z", np.nanmin(z), np.nanmax(z), "nan z", np.isnan(z).sum(), "nan t", np.isnan(t).sum(),
          "backward", (d < 0).sum(), "same time", (d == 0).sum())
np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clicks.npz"), **out)
print(sorted(x.decode() for x in names if x[:4] in (b"sw03", b"sw18", b"sw19", b"sw21")))
