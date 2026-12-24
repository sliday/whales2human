"""Label-free cross-tag coda matching on S19A (retag.csv).

Reads only Tag, TsTo, nClicks, ICI1..ICI40, REC, Date, codaNUM2018.
Does NOT read Focal or any caller label. Writes the matched pairs and
per-pair clock table used by hear_who_score.py.

Usage: python3 -I experiments/hear_who_match.py RETAG_CSV OUTDIR
"""
import sys, os, hashlib
import numpy as np
import pandas as pd

SHA = "see experiments/inputs.sha256 (S19A retag.csv)"
TOL = 0.002  # every ICI must agree within 2 ms
COARSE = 5.0  # s window around the pair's modal offset
LOCAL_K = 10  # neighbours each side for the local clock


def load(path):
    df = pd.read_csv(path, low_memory=False)
    df = df.reset_index().rename(columns={"index": "row"})
    df["row"] = df["row"] + 2  # CSV line number (header = 1)
    return df


def ici_matrix(d):
    cols = [f"ICI{i}" for i in range(1, 41)]
    return d[cols].to_numpy(float)


def match_pair(a, b):
    """Return list of (ia, ib, offset) with equal nClicks and all ICIs within TOL."""
    A = ici_matrix(a); B = ici_matrix(b)
    na = a["nClicks"].to_numpy(int); nb = b["nClicks"].to_numpy(int)
    ta = a["TsTo"].to_numpy(float); tb = b["TsTo"].to_numpy(float)
    out = []
    for i in range(len(a)):
        k = na[i] - 1
        if k < 2:
            continue
        same = np.where(nb == na[i])[0]
        if len(same) == 0:
            continue
        diff = np.abs(B[same, :k] - A[i, :k]).max(axis=1)
        for j in same[diff <= TOL]:
            out.append((i, j, ta[i] - tb[j]))
    return out


def main(path, outdir):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("retag.csv sha256", h)
    df = load(path)
    df["base"] = df["Tag"].str[:5]
    # S19A writes some months in Hebrew (March, May); normalise to dd-mm-yyyy
    heb = {"מרץ": "03", "מאי": "05"}
    df["Date"] = df["Date"].astype(str).replace(heb, regex=True)
    rows = []
    clocks = []
    for base, g in df.groupby("base"):
        tags = sorted(g["Tag"].unique())
        for x in range(len(tags)):
            for y in range(x + 1, len(tags)):
                a = g[g["Tag"] == tags[x]].reset_index(drop=True)
                b = g[g["Tag"] == tags[y]].reset_index(drop=True)
                if a["Date"].iloc[0] != b["Date"].iloc[0]:
                    continue
                m = match_pair(a, b)
                if not m:
                    print(tags[x], tags[y], "no candidate")
                    continue
                offs = np.array([o for _, _, o in m])
                # modal offset in 1 s bins
                bins = np.round(offs)
                vals, cnt = np.unique(bins, return_counts=True)
                mode = vals[cnt.argmax()]
                keep = [t for t in m if abs(t[2] - mode) <= COARSE]
                # one-to-one: keep for each a-row the candidate closest to median
                med = np.median([o for _, _, o in keep])
                best = {}
                for i, j, o in keep:
                    if i not in best or abs(o - med) < abs(best[i][2] - med):
                        best[i] = (i, j, o)
                bestb = {}
                for i, j, o in best.values():
                    if j not in bestb or abs(o - med) < abs(bestb[j][2] - med):
                        bestb[j] = (i, j, o)
                pairs = sorted(bestb.values())
                print(f"{tags[x]} {tags[y]} candidates {len(m)} near-mode {len(keep)} one-to-one {len(pairs)} mode {mode:.0f}")
                for i, j, o in pairs:
                    rows.append(dict(tagA=tags[x], tagB=tags[y], date=a["Date"].iloc[0],
                                     rowA=int(a["row"].iloc[i]), rowB=int(b["row"].iloc[j]),
                                     recA=a["REC"].iloc[i], recB=b["REC"].iloc[j],
                                     tA=a["TsTo"].iloc[i], tB=b["TsTo"].iloc[j],
                                     n=int(a["nClicks"].iloc[i]), offset=o,
                                     maxdici=float(np.abs(ici_matrix(a.iloc[[i]])[0, :a["nClicks"].iloc[i]-1]
                                                          - ici_matrix(b.iloc[[j]])[0, :a["nClicks"].iloc[i]-1]).max())))
    P = pd.DataFrame(rows)
    # local clock: median offset of the LOCAL_K nearest matches on each side (excluding itself),
    # within the same recording-file pair
    P["local"] = np.nan
    for key, g in P.groupby(["tagA", "tagB", "recA", "recB"]):
        g = g.sort_values("tA")
        o = g["offset"].to_numpy(); idx = g.index.to_numpy()
        for q in range(len(g)):
            nb = np.r_[o[max(0, q - LOCAL_K):q], o[q + 1:q + 1 + LOCAL_K]]
            if len(nb) >= 4:
                P.loc[idx[q], "local"] = np.median(nb)
    P["resid_ms"] = (P["offset"] - P["local"]) * 1000
    os.makedirs(outdir, exist_ok=True)
    P.to_csv(os.path.join(outdir, "matches.csv"), index=False)
    for key, g in P.groupby(["tagA", "tagB"]):
        r = g["resid_ms"].dropna()
        print(key, "n", len(g), "offset median %.4f IQR %.4f min %.4f max %.4f" % (
            g.offset.median(), g.offset.quantile(.75) - g.offset.quantile(.25), g.offset.min(), g.offset.max()),
              "| resid ms n %d median %.2f MAD %.2f q05 %.2f q95 %.2f" % (
            len(r), r.median() if len(r) else np.nan, (r - r.median()).abs().median() if len(r) else np.nan,
            r.quantile(.05) if len(r) else np.nan, r.quantile(.95) if len(r) else np.nan))
    for key, g in P.groupby(["tagA", "tagB", "recA", "recB"]):
        r = g["resid_ms"].dropna()
        print("  ", key, len(g), "off %.4f..%.4f" % (g.offset.min(), g.offset.max()),
              "resid hist(ms):", np.histogram(r.clip(-40, 40), bins=[-40, -20, -10, -5, -2, 2, 5, 10, 20, 40])[0].tolist())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
