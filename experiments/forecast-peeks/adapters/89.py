"""T-1420, experiments/caller_ascent.py, panels GoM_held and NonDominica_transfer (S429C).
Moment: t0, the time of the wearer's latest click before a grid time. Known: clicks (time, depth) up to and with t0.
ListOfTagsUsed.txt is not among the files held here. It gives place and sex of a tag only. The same facts stand in
the repository's own experiments/caller-ascent-rows.tsv under the first eight hex digits of SHA-256(tag)."""
import csv, hashlib, importlib.util, tempfile
from pathlib import Path
import numpy as np

PANELS = ("GoM_held", "Azores", "Norway", "Mediterranean", "Kaikoura", "Delaware")


def module(repo):
    s = importlib.util.spec_from_file_location("ca", f"{repo}/experiments/caller_ascent.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def tag_list(repo, clall):
    """tag -> location, year, sex, date_key, as load_tag_list gives it, for all tags with an eligible window"""
    known = {}
    for r in csv.DictReader(open(f"{repo}/experiments/caller-ascent-rows.tsv"), delimiter="\t"):
        if r["source_id"] == "S429C": known[r["tag_hash8"]] = ("GoM" if r["split"].startswith("GoM") else r["split"], r["sex"])
    out = {}
    with open(clall, "rb") as f:
        next(f); last = None
        for line in f:
            p = line.split()
            if len(p) < 4 or p[2] == last: continue
            last = p[2]; tag = last.strip(b'"').decode("ascii", "replace"); h = hashlib.sha256(tag.encode()).hexdigest()[:8]
            if h in known: out[tag] = dict(location=known[h][0], year=2000 + int(tag[2:4]), sex=known[h][1], date_key=tag[:8])
    assert len(out) == len(known), (len(out), len(known))
    return out


def load(repo, data):
    m = module(repo); clall = Path(data, "S429C", "clall.txt")
    meta = tag_list(repo, clall)
    with tempfile.TemporaryDirectory() as d:   # source rows, gone when the block ends
        cache = Path(d) / "clicks89.npz"; b = {}
        with open(clall, "rb") as f:      # one pass over the 417 MB file; rows of listed tags in file order, as stream_s429c:510-538
            next(f)
            for line in f:
                p = line.split()
                if len(p) < 4: continue
                t = p[2].strip(b'"').decode("ascii", "replace")
                if t not in meta or m.split_of(meta[t]["location"], meta[t]["year"]) not in PANELS: continue
                try: s, z = float(p[1]), float(p[3])
                except ValueError: continue
                x = b.setdefault(t, ([], [])); x[0].append(s); x[1].append(z)
        np.savez(cache, **{t: np.array(v) for t, v in b.items()}); b.clear()
        with np.load(cache) as q: tags = {t: tuple(q[t]) for t in q.files}
    return dict(m=m, meta=meta, tags=tags)


def rows(T, tag): return T["m"].extract_tag_windows(tag, T["meta"][tag], *T["tags"][tag])[0]


def forecasts(T):
    return [dict(id=f"{r['tag']}-{r['t0']}", t=r["t0"], tag=t, y=r["y_ascent"], split=r["split"], silent=r["confirmed_silence"])
            for t in T["tags"] for r in rows(T, t) if not r["censored"]]


def inputs(T, f):   # the grid step is 240 s, so at most one row lies within 5.5 s
    r = [r for r in rows(T, f["tag"]) if abs(r["t0"] - f["t"]) < 5.5]
    if not r: return None
    return dict(zip(T["m"].K_NAMES + T["m"].V_NAMES, r[0]["k"] + r[0]["v"]))


def put(T, f, s, z): return dict(T, tags=dict(T["tags"], **{f["tag"]: (s, z)}))


def cut(T, f):
    s, z = T["tags"][f["tag"]]; k = s <= f["t"]
    return put(T, f, s[k], z[k])


def jolt(T, f):     # later clicks stay, but 10 % faster after the next one and 200 m deeper
    s, z = T["tags"][f["tag"]]; k = s > f["t"]; s, z = s.copy(), z.copy()
    n = s[k].min(); s[k] = n + .9 * (s[k] - n); z[k] += 200
    return put(T, f, s, z)


def back(T, f):     # the click at t0 is taken away: the forecast is made from the click before
    s, z = T["tags"][f["tag"]]; k = s != f["t"]
    return put(T, f, s[k], z[k])


def plant(T, f):   # the program's z_sd_60 (SD of click depths from t0 - 60 s) taken one click too far, to the first click after t0
    s, z = T["tags"][f["tag"]]; k = np.isfinite(s) & np.isfinite(z); s, z = s[k], z[k]
    o = np.argsort(s, kind="mergesort"); s, z = s[o], z[o]
    return float(np.std(z[np.searchsorted(s, f["t"] - 60, side="left"):np.searchsorted(s, f["t"], side="right") + 1]))
