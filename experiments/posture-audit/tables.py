"""Makes again the seven tables of this repository that hold angles of tag wearers, and a copy of the repository with the repaired ones.

  python3 tables.py DATA COPY     from the top folder of a copy of the repository at bf37bffd4 to which experiments/nose-axis and
                                  experiments/posture-audit have been added

First every table from the files as released, which has to give the published table. Then with the whole posture put right (turned.py).
COPY is a new folder: the repository with the seven repaired tables. Where a program checks a table, the old checksum is replaced by
the new one. For the commands of the third list: python3 run.py DATA --tables COPY [ID ...]

retag_context.csv and dialogue_motion.csv are worked out here by the definitions of motion() in galapagos-ocean/extensions/dominica.py,
which needs more sources. The other five come from the programs that made them. Needs NumPy and SciPy, takes about three minutes.
"""
import contextlib
import csv
import gzip
import hashlib
import io
import shutil
import subprocess
import sys
import tempfile
from math import floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMINICA = "experiments/galapagos-ocean/extensions/dominica/"
FIELDS = "depth_m vertical_ms pitch_deg roll_abs_deg heading_change_deg accel_norm_sd".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def before_coda(data, whole):
    """retag_context.csv and dialogue_motion.csv: the wearer's motion in the last seconds before each coda"""
    import numpy as np
    from scipy.io import loadmat
    sys.path[:0] = [str(HERE.parent / "nose-axis"), str(HERE.parent / "compass-repair")]
    from frame import put_right
    from turned import TAGS
    files = {"sw" + f.name[5:9]: f for f in sorted((data / "S06").glob("sw*prh1*.mat"))}
    for name, source, tag_of in (("retag_context.csv", "retagged.csv", lambda r: r["Tag"]), ("dialogue_motion.csv", "sperm-whale-dialogues.csv", lambda r: r["REC"][:6])):
        text = Path(DOMINICA + name).read_text()
        rows = list(csv.DictReader(text.splitlines()))
        calls = dict(enumerate(csv.DictReader(open(data / source, encoding="utf-8-sig")), 2))
        order = sorted((k for k, r in enumerate(rows) if r["motion"] == "ok"), key=lambda k: tag_of(calls[int(rows[k]["row"])]))
        now, d, far = None, None, 0.
        for k in order:
            call = calls[int(rows[k]["row"])]
            tag = tag_of(call)
            if tag != now:
                now, d = tag, loadmat(files[tag])
                if whole and files[tag].name[:9] in TAGS:
                    with contextlib.redirect_stderr(io.StringIO()):
                        d = put_right(d, files[tag].name[:9], whole=True)
                d = {f: np.squeeze(d[f]) for f in ("p", "fs", "pitch", "roll", "head", "A")}
            tick = floor(10 * float(call["TsTo"]) + 1e-9)
            i = np.floor(np.arange(tick - 64, tick + 1) * float(d["fs"]) / 10).astype(int)
            p, pitch, roll, head, a = (d[f][i] for f in ("p", "pitch", "roll", "head", "A"))
            h = slice(-60, -10)
            values = [np.median(p[-5:]), (np.median(p[-15:-10]) - np.median(p[:5])) / 5, np.degrees(np.median(pitch[h])), np.degrees(np.median(abs(roll[h]))),
                      np.degrees((head[-11] - head[-61] + np.pi) % (2 * np.pi) - np.pi), np.std(np.linalg.norm(a[h], axis=1))]
            for f, v in zip(FIELDS, values):
                gap = abs(float(v) - float(rows[k][f]))
                far = max(far, gap)
                if gap > 6e-6:                                       # the published cells have five decimals
                    rows[k][f] = str(round(float(v), 5))
        end = "\r\n" if b"\r\n" in Path(DOMINICA + name).read_bytes() else "\n"
        head = text.splitlines()[0].split(",")
        yield DOMINICA + name, (",".join(head) + end + "".join(",".join(r[h] for h in head) + end for r in rows)).encode()


def ascent(data, out):
    """the two tables of ascent_061c.py by its own function, with as many decimals as the published cells"""
    sys.path.insert(0, "experiments")
    import ascent_061c as m

    def number(v, like):
        if v == "" or isinstance(v, str):
            return str(v)
        if like == "" or "e" in like:
            return repr(float(v))
        n = len(like.split(".")[1]) if "." in like else 0
        return f"{float(v):.{n}f}" if n else str(int(round(float(v))))

    for f, values in zip((m.MINUTES, m.MOTION), m.derive(Path(data))):
        old = list(csv.reader(open(f, newline="")))
        end = "\r\n" if b"\r\n" in Path(f).read_bytes() else "\n"
        with open(Path(out) / Path(f).name, "w", newline="") as o:
            w = csv.writer(o, lineterminator=end)
            w.writerow(old[0])
            w.writerows([number(v, x) for v, x in zip(new, row)] for row, new in zip(old[1:], values))


def by_programs(data, top, mode, out):
    """the other five tables, from the programs that made them; top is the folder in which they run"""
    from run import links

    def go(*words):
        p = subprocess.run([sys.executable, str(HERE / "turned.py"), mode, *map(str, words)], cwd=top, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"{words[0]}: {p.stderr[-600:]}")
        return p.stdout

    go("experiments/quorum_descent.py", "--s19a", data / "retag.csv", "--s06-dir", data / "S06", "--out-tsv", out / "rows.tsv")
    yield "experiments/quorum-descent-rows.tsv", (out / "rows.tsv").read_bytes()
    yield "experiments/who-bends-first/departures-061.csv", go("experiments/who-bends-first/table_061.py", data / "S06").encode()
    go(HERE / "tables.py", "--ascent", data, out)
    for name in ("ascent-061-minutes.csv", "ascent-061c-motion.csv"):
        yield "experiments/" + name, (out / name).read_bytes()
    links(data, out / "W", True)
    go("experiments/search-effort/replay.py", out / "W", "--derive")
    yield "experiments/search-effort/motion.csv.gz", (out / "W/motion.csv").read_bytes()


def put(copy, name, new):
    """a repaired table in the place of the published one, and its checksum in the place of the old one"""
    f = copy / name
    old = gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_bytes()
    f.write_bytes(gzip.compress(new, mtime=0) if f.suffix == ".gz" else new)
    n = 0
    for g in (copy / "experiments").rglob("*"):
        if g.is_file() and g.suffix in (".py", ".sha256", ".csv", ".json", ".txt", ".md") and g.stat().st_size < 3e6 and "posture-audit" not in g.parts:
            b = g.read_bytes()
            if sha(old).encode() in b:
                g.write_bytes(b.replace(sha(old).encode(), sha(new).encode()))
                n += 1
    a, b = old.decode().splitlines(), new.decode().splitlines()
    print(f"{name}: {sum(x != y for x, y in zip(a, b)):,} of {len(a) - 1:,} rows change, new checksum {sha(new)}, put into {n} files", flush=True)


def main():
    data, copy = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if copy.exists():
        sys.exit(f"{copy} exists already")
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder)
        (out / "raw").mkdir()
        (out / "whole").mkdir()
        for source in (before_coda(data, False), by_programs(data, Path.cwd(), "raw", out / "raw")):
            for name, new in source:
                old = gzip.decompress(Path(name).read_bytes()) if name.endswith(".gz") else Path(name).read_bytes()
                print(name, "from the files as released:", "the published table, byte for byte" if new == old else "DIFFERS", flush=True)
                if new != old:
                    sys.exit(1)
        shutil.copytree(Path.cwd(), copy, ignore=shutil.ignore_patterns(".git"))
        for name, new in before_coda(data, True):
            put(copy, name, new)
        for name, new in by_programs(data, copy, "whole", out / "whole"):
            put(copy, name, new)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--ascent"]:
        ascent(*sys.argv[2:])
    elif len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    else:
        main()
