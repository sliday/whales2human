"""S06 without the hours after a tag had come off its whale, for any program of this repository.

  python3 cut.py make INPUTS CUT              copy a folder of inputs, in which records, calls and clicks end where the tag came off
  python3 cut.py run CUT PROGRAM [arguments]  run a program unchanged on the copy
  python3 cut.py whole PROGRAM [arguments]    run it on the inputs as they are

INPUTS holds the files of S06 (`*prh*.mat`) and any tables, in any folders. In CUT every array of a record that is as long as `p`
ends at the off time, and the rows of that tag from that time on are missing in the tables of S01 and S19A and in the click list of
S429C. All other files are links. The times are `off_whale_s` of ../behaviour-labels/deployments.csv (T-1632) with two changes, see
plan.md. A program that checks an input by its SHA-256, SHA-1 or MD5 gets the sum of the original file. Worker processes start as
forks, so they get it too, except on Windows, which has no fork. Needs numpy and scipy.
"""
import csv
import hashlib
import io
import json
import multiprocessing
import os
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHANGED = {"134a": 13510.0, "115b": 3220.0}                        # s, see plan.md
S01_AHEAD = {"133a": 7446.3}                                       # s, clock of S01 on this tag against S06 and S19A (#79)
CLICKS_OF = {"sw16_134ad": "sw16_134a", "sw16_134a": ""}           # S429C: our 134a is 134ad there, its 134a is a whale off Norway
SUMS = "sha256", "sha1", "md5"


def times():
    """{"106a": 30598.0, ...} for the 25 tags that recorded on after they had come off."""
    rows = csv.DictReader(open(HERE.parent / "behaviour-labels/deployments.csv"))
    off = {r["tag"].split("_")[1]: float(r["off_whale_s"]) for r in rows if r["off_from"] != "end of record"}
    return off | CHANGED


def cut_record(file, off):
    """A `prh` file whose arrays end `off` seconds after its start."""
    import numpy as np
    import scipy.io
    m = {k: v for k, v in scipy.io.loadmat(file).items() if not k.startswith("__")}
    n = m["p"].size
    k = int(off * float(np.ravel(m["fs"])[0]))
    for name, v in m.items():
        if n in v.shape:
            m[name] = v[:k] if v.shape[0] == n else v[:, :k]
    b = io.BytesIO()
    scipy.io.savemat(b, m)
    return b.getvalue()


def cut_table(text, off):
    """A table without the rows of a tag from its off time on, or None if it is not one of the three. Other lines stay as they are."""
    lines = text.splitlines(keepends=True)
    clicks = lines[0].startswith('"sss" "tag"')                    # S429C: "row" seconds "sw14_106a" depth
    head = next(csv.reader([lines[0].lstrip("\ufeff")]))
    who = "Tag" if "Tag" in head else "REC"                        # S19A: sw106a, S01: sw106a001_124
    if not clicks and not {who, "TsTo"} <= set(head):
        return None
    kept = [lines[0]]
    for line in lines[1:]:
        if clicks:
            _, s, tag = line.split(" ", 3)[:3]
            tag = re.fullmatch(r"sw1[456]_(\d+[a-z])", CLICKS_OF.get(tag.strip('"'), tag.strip('"')))
        else:
            r = next(csv.reader([line]))
            tag, s = re.match(r"sw(\d+[a-z])", r[head.index(who)]), r[head.index("TsTo")]
        end = off.get(tag[1], float("inf")) if tag else float("inf")
        if not clicks and who == "REC" and tag:
            end += S01_AHEAD.get(tag[1], 0)
        if end == float("inf") or not s or float(s) < end:
            kept.append(line)
    return "".join(kept)


def make(inputs, cut):
    inputs, cut, off, sums, done = Path(inputs).resolve(), Path(cut), times(), {}, {}
    for folder, _, names in os.walk(inputs, followlinks=True):
        for f in map(Path(folder).joinpath, sorted(names)):
            to, real, new = cut / f.relative_to(inputs), f.resolve(), None
            to.parent.mkdir(parents=True, exist_ok=True)
            if real in done:
                os.link(done[real], to)
                continue
            tag = re.match(r"sw1[456]_(\d+[a-z])prh\d*\.mat$", f.name)
            if tag and tag[1] in off:
                new = cut_record(real, off[tag[1]])
            elif f.suffix in (".csv", ".txt"):
                new = cut_table(real.read_bytes().decode("utf-8", "surrogateescape"), off)
                new = new and new.encode("utf-8", "surrogateescape")
            old = real.read_bytes() if new else None
            if new is None or new == old:
                to.symlink_to(real)
                continue
            to.write_bytes(new)
            done[real] = to
            for h in SUMS:
                sums[hashlib.new(h, new).hexdigest()] = hashlib.new(h, old).hexdigest()
            print(f"{to.relative_to(cut)}: {len(old)} -> {len(new)} bytes", flush=True)
    (cut / "sums.json").write_text(json.dumps(sums, indent=0))


class Sum:
    """A hash object that answers with the sum of the original file."""

    def __init__(self, real, table):
        self._real, self._table = real, table

    def hexdigest(self, *a):
        x = self._real.hexdigest(*a)
        return self._table.get(x, x)

    def digest(self, *a):
        x = self._real.digest(*a).hex()
        return bytes.fromhex(self._table.get(x, x))

    def copy(self):
        return Sum(self._real.copy(), self._table)

    def __getattr__(self, name):
        return getattr(self._real, name)


def patch(cut):
    """With a copy, hashlib answers with the sums of the originals. With CUT_LOG set, the S06 files that a program opens are written there."""
    log = os.environ.get("CUT_LOG")
    if log:
        import scipy.io
        real, off = scipy.io.loadmat, times()

        def loadmat(file, *a, **k):
            found = real(file, *a, **k)
            name = Path(str(getattr(file, "name", file))).name.replace(" ", "_")
            tag = re.match(r"sw1[456]_(\d+[a-z])prh", name)
            if tag or not isinstance(file, (str, os.PathLike)):    # a record read from memory has no name
                with open(log, "a") as f:
                    print(name if tag else "memory", int(not tag or tag[1] in off), file=f)
            return found
        scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat
    if cut:
        table, new = json.loads((Path(cut) / "sums.json").read_text()), hashlib.new
        for h in SUMS:
            setattr(hashlib, h, lambda *a, _f=getattr(hashlib, h), **k: Sum(_f(*a, **k), table))
        hashlib.new = lambda name, *a, **k: Sum(new(name, *a, **k), table)
        if hasattr(hashlib, "file_digest"):
            digest = hashlib.file_digest
            hashlib.file_digest = lambda f, name, **k: Sum(digest(f, name if isinstance(name, str) else name()._real.name, **k), table)


if __name__ == "__main__":
    mode, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if mode == "make" and len(rest) == 2:
        make(*rest)
    elif mode == "run" and len(rest) > 1 or mode == "whole" and rest:
        if "fork" in multiprocessing.get_all_start_methods():
            multiprocessing.set_start_method("fork")               # or the workers of a process pool do without patch()
        patch(rest.pop(0) if mode == "run" else None)
        sys.argv = rest
        sys.path.insert(0, str(Path(rest[0]).resolve().parent))
        runpy.run_path(rest[0], run_name="__main__")
    else:
        print(__doc__)
