"""The test of order_arrow.py on two more tables. Plan: order-arrow-plan.md, section Two more tables.

python3 -I experiments/order_arrow_transfer.py mediterranean|caribbean FILE [--even N | --looks]
"""
import csv
import hashlib
import io
import pathlib
import re
import sys
import zipfile
from collections import defaultdict
from xml.etree import ElementTree

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from order_arrow import Arrow, form, plant_even

SHA = {"mediterranean": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "caribbean": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"}


def full(raw):
    """Rows of sheet FULL."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(io.BytesIO(raw))
    words = ["".join(t.text or "" for t in e.iter(ns + "t")) for e in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
    names = [e.get("name") for e in ElementTree.fromstring(z.read("xl/workbook.xml")).iter(ns + "sheet")]
    head = None
    for _, row in ElementTree.iterparse(z.open(f"xl/worksheets/sheet{names.index('FULL') + 1}.xml")):
        if row.tag == ns + "row":
            got = {re.sub(r"\d", "", c.get("r")): (words[int(c.find(ns + "v").text)] if c.get("t") == "s" else c.find(ns + "v").text)
                   for c in row if c.find(ns + "v") is not None}
            row.clear()
            if head:
                yield {head[k]: v for k, v in got.items() if k in head}
            else:
                head = got


def blocks(name, path, years=None, plain=False):
    """A block is one recording file in catalogue order. Files of 10 calls or more that look sorted by click count are left out.
    After the result: only some years, or calls told apart by their number of clicks alone."""
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        raise SystemExit("Expected the pinned table from SOURCES.md")
    files = defaultdict(list)
    if name == "mediterranean":
        for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
            files[r["loc"], r["date"], r["file"]].append((int(r["codanum"]), int(r["nclicks"]), r["codatype"]))
    else:
        for r in full(raw):
            n = int(r["NumClicks"])
            if 1996 <= int(r["Year"]) <= 2017 or n < 3 or years and int(r["Year"]) not in years:
                continue
            g = [float(r.get(f"ICI{k}") or 0) for k in range(1, n)]
            if min(g) > 0:
                files["all", f"{r['Year']}-{r['Month']}-{r['Day']}", r["REC"]].append((int(r["coda#"]), n, str(n) if plain else form(g)))
    rng, out, left = np.random.default_rng(0), [], 0
    for key, v in sorted(files.items()):
        v.sort()
        n = np.array([x[1] for x in v])
        if len(v) >= 10 and len(set(n)) > 1 and np.mean(np.diff(n) < 0) < .5 * np.mean([np.mean(np.diff(rng.permutation(n)) < 0) for _ in range(100)]):
            left += 1
            continue
        out.append((key[0], key[1], [[x[2] for x in v]]))
    return out, left


def looks(path):
    """After the result: where does the Caribbean lean sit?"""
    for name, more in (("1981 to 1995", dict(years=range(1981, 1996))), ("2018 to 2020", dict(years=range(2018, 2021))), ("number of clicks only", dict(plain=True))):
        a = Arrow(blocks("caribbean", path, **more)[0])
        x, p, _, _ = a.test(10000, np.random.default_rng(1))
        print(f"{name}: {sum(q[4].sum() for q in a.parts):.0f} neighbors, {50 + 50 * x:.1f}% right, p {p:.4f}")


def main():
    if "--looks" in sys.argv:
        return looks(sys.argv[2])
    b, left = blocks(*sys.argv[1:3])
    a = Arrow(b)
    print(f"{sys.argv[1]}: {len(b)} files, {left} sorted files left out, {len({x[1] for x in b})} dates, "
          f"{sum(p[4].sum() for p in a.parts):.0f} unlike neighbors of a pair seen on two dates", flush=True)
    if "--even" in sys.argv:
        times = int(sys.argv[-1])
        for q in (.5, .56, .6, .65, .7):
            hit = 0
            for w in range(times):
                rng = np.random.default_rng([w, int(1000 * q)])
                hit += plant_even(a, q, rng).test(400, rng)[1] < .025
            print(f"  {100 * q:.0f}% in order: found {hit}/{times}", flush=True)
        return
    x, p, q, _ = a.test(10000, np.random.default_rng(1))
    print(f"  which came first: {50 + 50 * x:.1f}% right, chance up to {50 + 50 * q:.1f}%, p {p:.4f}")


if __name__ == "__main__":
    main()
