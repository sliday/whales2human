"""Which numbers of the pages do the saved outputs print? Plan: plan.md.

python3 experiments/discovery-numbers/match.py OUT [--missing FILE] [--printed FILE]   OUT is the folder written by run.py
"""
import argparse
import csv
import pathlib
import random
import re
import subprocess

BASE = "4ba6d7d26"
ROOT = pathlib.Path(__file__).resolve().parents[2]
NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)?\.?\d+"


def at_base(path):
    r = subprocess.run(["git", "show", f"{BASE}:{path}"], cwd=ROOT, capture_output=True)
    return r.stdout.decode("utf8", "replace") if r.returncode == 0 else ""


def section(anchor, guide):
    for part in re.split(r"(?m)^(?=##+ )", guide):
        head = re.sub(r"[^\w\- ]", "", part.split("\n")[0].lstrip("# ").lower()).strip().replace(" ", "-")
        if head == anchor:
            return part
    return ""


def tables(page, guide):
    """Committed tables linked by the page or by its section of the guide."""
    text = at_base(f"discoveries/{page}.md")
    names = set(re.findall(r"\]\(\.\./(experiments/[\w./-]+\.(?:csv|tsv|txt))\)", text))
    for anchor in set(re.findall(r"experiments/README\.md#([\w-]+)", text)):
        names |= {"experiments/" + n for n in re.findall(r"\]\(([\w./-]+\.(?:csv|tsv|txt))\)", section(anchor, guide))}
    return {n: at_base(n) for n in sorted(names)}


def numbers(text):
    """Scored numbers of a page: (kind, text as written, line)."""
    text = re.sub(r"(?ms)^```.*?^```", lambda m: "\n" * m[0].count("\n"), text)
    out, seen = [], set()
    for k, line in enumerate(text.split("\n"), 1):
        line = re.sub(r"\]\([^)]*\)|`[^`]*`|https?://\S+|<[^>]*>", " ", line).replace("*", "").replace("−", "-").replace("–", " – ")
        line = re.sub(r"\b(?:19|20)\d\d-\d\d-\d\d\b|\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)(?: \d{4})?|\b(?:1[89]|20)\d\d\b|#\d+|\b[TSWF]-?\d+\w*|\b(?:Python|NumPy|SciPy) [\d.]+\+?|\d+(?:\.\d+){2,}", " ", line)
        def take(m, kind):
            t = re.sub(r"\s+", " ", m[0].strip())
            if (kind, t) not in seen:
                seen.add((kind, t))
                out.append((kind, t, k))
            return " "
        line = re.sub(r"(?<![\w./])(\d[\d,]*)\s*(?:/|out of|of)\s*(\d[\d,]*)(?![\w/]|\.\d)", lambda m: take(m, "fraction"), line)
        line = re.sub(rf"(?<![\w.,]){NUM}\s*%", lambda m: take(m, "percent"), line)
        line = re.sub(r"(?<![\w.])(?:\d[\d,]*)?\.\d+(?![\w.]*\d)", lambda m: take(m, "decimal"), line)
        for m in re.finditer(r"(?<![\w.,/-])(\d{1,3}(?:,\d{3})+|\d{3,})(?![\w/]|[.,]\d)", line):
            take(m, "whole")
    return out


class Output:
    def __init__(self, text):
        text = text.replace("−", "-")
        self.values = sorted({float(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+(?:e-?\d+)?|\.\d+|\d+", text)})
        self.set = {round(v, 9) for v in self.values}
        self.pairs = {(int(float(a.replace(",", ""))), int(float(b.replace(",", "")))) for a, b in
                      re.findall(r"(\d[\d,]*(?:\.0+)?)\s*(?:/|out of|of)\s*(\d[\d,]*)(?:\.0+)?", text)}
        self.lines = [set(re.findall(r"(?<![\d.])\d+(?!\.?\d)", l.replace(",", " "))) for l in text.split("\n")]

    def near(self, v, digits):
        import bisect
        half = .5 * 10 ** -digits + 1e-9 * max(1, abs(v))
        i = bisect.bisect_left(self.values, v - half)
        return i < len(self.values) and self.values[i] <= v + half

    def has(self, kind, text):
        if kind == "fraction":
            a, b = (int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", text))
            return "printed" if (a, b) in self.pairs else "same line" if any(str(a) in l and str(b) in l for l in self.lines) else ""
        t = text.rstrip("% ").replace(",", "")
        d = len(t.split(".")[1]) if "." in t else 0
        v = float(t)
        ok = self.near(v, d) or kind == "percent" and self.near(v / 100, d + 2)
        return "printed" if ok else ""


def altered(kind, text, rng):
    if kind == "fraction":
        a, b = (int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", text))
        s = rng.choice((-1, 1)) * rng.randint(1, 3)
        return f"{max(0, a + s) if rng.random() < .5 else a}/{b}" if rng.random() < .5 or b + s < 1 else f"{a}/{b + s}"
    t = text.rstrip("% ").replace(",", "")
    d = len(t.split(".")[1]) if "." in t else 0
    v = float(t) + rng.choice((-1, 1)) * (rng.randint(3, 9) * 10 ** -d if d else rng.randint(1, 9))
    return f"{abs(v):.{d}f}" + ("%" if kind == "percent" else "")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("--missing", type=pathlib.Path)
    p.add_argument("--printed", type=pathlib.Path, help="also list the numbers that were found")
    a = p.parse_args()
    guide, rng = at_base("experiments/README.md"), random.Random(23)
    pages = list(dict.fromkeys(l.split("\t")[0] for l in (pathlib.Path(__file__).parent / "commands.tsv").read_text(encoding="utf8").splitlines()))
    kinds = {k: [0, 0, 0, 0, 0] for k in ("fraction", "percent", "decimal", "whole")}     # all, printed, same line, altered tried, altered found
    rows, found = [], []
    for page in pages:
        text = "\n".join(f.read_text(encoding="utf8", errors="replace") for f in sorted((a.out / page).iterdir()) if f.suffix != ".err")
        tab = tables(page, guide)
        o = Output(text + "\n" + "\n".join(tab.values()))
        every, miss = numbers(at_base(f"discoveries/{page}.md")), 0
        for kind, t, line in every:
            r = o.has(kind, t)
            c = kinds[kind]
            c[0] += 1
            c[1] += r == "printed"
            c[2] += r == "same line"
            if r == "printed":
                for _ in range(20):
                    x = altered(kind, t, rng)
                    if x.replace(" ", "") != t.replace(" ", "").replace(" of ", "/"):
                        c[3] += 1
                        c[4] += o.has(kind, x) == "printed"
            if r == "printed":
                found.append((page, line, kind, t))
            else:
                rows.append((page, line, kind, t, r))
                miss += not r
        print(f"{page}: {len(every)} scored, {miss} not found, tables {len(tab)}")
    for k, (n, y, s, t, f) in kinds.items():
        print(f"{k}: {n} scored, {y} printed, {s} in one line, altered numbers found {f}/{t} = {f / max(t, 1):.0%}")
    if a.printed:
        with a.printed.open("w", encoding="utf8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([("page", "line", "kind", "number"), *found])
    if a.missing:
        with a.missing.open("w", encoding="utf8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([("page", "line", "kind", "number", "found"), *rows])


if __name__ == "__main__":
    main()
