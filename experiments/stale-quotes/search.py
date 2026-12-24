"""Find quotes of numbers that the quoted page printed once and does not print today. Plan: plan.md

python3 -I experiments/stale-quotes/search.py [REVISION] > experiments/stale-quotes/suspects.csv
Reads the Git history of this repository, nothing else. Counts go to stderr.
"""
import collections
import csv
import hashlib
import posixpath
import re
import subprocess
import sys

rev = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
DIRS = ["discoveries", "theories/current", "theories/failed"]


def git(*args, data=None):
    return subprocess.run(["git", *args], input=data, capture_output=True, check=True).stdout


def blobs(ids):
    """Contents of many blobs in one call."""
    out, raw, at = {}, git("cat-file", "--batch", data="\n".join(ids).encode() + b"\n"), 0
    for i in ids:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        out[i] = raw[end + 1:end + 1 + size].decode("utf8", "replace")
        at = end + 2 + size
    return out


def result(path):
    return path.endswith(".md") and posixpath.dirname(path) in DIRS and not path.endswith("README.md")


today = {p: i for i, p in (x.split()[2:] for x in git("ls-tree", "-r", rev, "--", *DIRS, "README.md", "LOG.md").decode().replace("\t", " ").splitlines())}
names = collections.Counter(posixpath.basename(p) for p in today if result(p))
pages = {p for p in today if result(p)}


def key(path):
    """A page keeps its history when it moves between folders. Eleven names stand in two folders today; those go by path."""
    return path if names[posixpath.basename(path)] > 1 else posixpath.basename(path)


def target(link, start):
    if re.match(r"https?:", link):
        m = re.match(r"https?://github\.com/DenisSergeevitch/whales2human/(?:blob|raw)/[^/]+/(.+\.md)", link)
        return m[1] if m else ""
    return posixpath.normpath(posixpath.join(posixpath.dirname(start), link))
main, ever = collections.defaultdict(dict), collections.defaultdict(set)
when = ""
for line in git("log", "--first-parent", "-m", "--raw", "--no-abbrev", "--no-renames", "--format=C %cI", rev, "--", *DIRS).decode().splitlines():
    if line.startswith("C "):
        when = line[2:]
    elif line.startswith(":"):
        info, path = line.split("\t")
        new = info.split()[3]
        if result(path) and set(new) != {"0"}:
            main[key(path)].setdefault(new, when)       # newest first, so this is the last day it came
for line in git("rev-list", "--objects", rev, "--", *DIRS).decode().splitlines():
    i, _, path = line.partition(" ")
    if result(path):
        ever[key(path)].add(i)
need = set(today.values()) | {i for d in main.values() for i in d} | {i for s in ever.values() for i in s}
text = blobs(sorted(need))

NUMBER = re.compile(r"(?<![\w.,/#-])[−+-]?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d*\.\d+|\d+)(?![\w/]|[.,]\d)(\s?%)?")
DROP = re.compile(r"`[^`]*`|https?://\S+|\b\d{4}-\d\d-\d\d\b|\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)(?: (?:19|20)\d\d)?|\b(?:19|20)\d\d\b|\b[A-Z]+-?\d+\w*|#\d+|\bsw\d+\w*")


def numbers(s, every=False):
    """Numbers of a text as (value, decimals, percent). Links lose their address and, if it is only a name, their text."""
    s = DROP.sub(" ", re.sub(r"\]\([^)]*\)", "] ", s))
    out = []
    for m in NUMBER.finditer(s):
        t = m[1].replace(",", "")
        d = len(t.split(".")[1]) if "." in t else 0
        if every or d or m[2] or len(t) >= 3 or "," in m[1]:
            out.append((float(t), d, bool(m[2])))
    return out


def stands(v, d, percent, have):
    """Is there a number that gives v when rounded to d decimals? Shares and percent count as the same."""
    tries = [(v, d)] + ([(v / 100, d + 2)] if percent or v > 1 else []) + ([(v * 100, max(d - 2, 0))] if v <= 1 else [])
    return any(abs(w - x) <= .5 * 10 ** -k + 1e-9 for x, k in tries for w in have)


SHORT = re.compile(r"(?:\b(?:al|e\.g|i\.e|vs|cf|ca|approx|Fig|Figs|No|Nos|Eq|St|Dr|pp?)|\b[A-Z])\.$")
STARTS = re.compile(r"\s*(?:[-*+] |\d+[.)] |#|<|!\[)")


def blocks(s):
    """Paragraphs, list items, headings and table rows as (first line, text). A wrapped paragraph is one block, its line breaks stay."""
    block, first, code = [], 0, False
    for k, line in enumerate(s.replace("\r", "").split("\n"), 1):
        bare = re.sub(r"^\s*>\s?", "", line)
        fence = bare.lstrip().startswith("```")
        alone = code or fence or bare.lstrip().startswith(("|", "#"))
        if block and (alone or not bare.strip() or STARTS.match(bare)):
            yield first, "\n".join(block)
            block = []
        code ^= fence
        if alone:
            yield k, bare
        elif bare.strip():
            if not block:
                first = k
            block.append(bare)
            if line.endswith(("  ", "\\")):
                yield first, "\n".join(block)
                block = []
    if block:
        yield first, "\n".join(block)


def sentences(s):
    """Every sentence or table row as (line, text). A sentence may run over several lines. Until the review of #2625 it was cut at each line break."""
    for k, block in blocks(s):
        if block.lstrip().startswith("|"):
            yield k, block
            continue
        at = 0
        for m in list(re.finditer(r"(?<=[.!?])[*_)]*\s+(?=[A-Z*\[_(])", block)) + [None]:
            end = m.start() if m else len(block)
            if m and SHORT.search(block[at:end]):
                continue
            yield k + block[:at].count("\n"), block[at:end]
            at = m.end() if m else end


def quotes(path, s):
    """(line of the first link, the sentence on one line, the pages it points to) for every sentence of a page."""
    for k, x in sentences(s):
        to, line = set(), k
        for m in re.finditer(r"\]\(([^)#\s]+\.md)|/pull/(\d+)", x):
            q = target(m[1], path) if m[1] else one.get(m[2], "")
            if q in pages and q != path:
                line = line if to else k + x[:m.start()].count("\n")
                to.add(q)
        yield line, " ".join(x.split()), to


pr = collections.defaultdict(set)
for line in text[today["LOG.md"]].splitlines():
    if line.startswith("| 20"):
        cells = line.strip().strip("|").split(" | ")
        found = {p for c in cells[1:2] for p in re.findall(r"\]\(((?:theories|discoveries)/[^)#]+\.md)", c)} & pages
        for n in re.findall(r"/pull/(\d+)\)", " ".join(cells[2:4]))[:1]:
            pr[n] |= found
one = {n: next(iter(s)) for n, s in pr.items() if len(s) == 1}

values = {}


def have(i):
    if i not in values:
        values[i] = [x[0] for x in numbers(text[i], True)]
    return values[i]


out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["id", "from", "line", "to", "number", "class", "old_version", "quote"])
count = collections.Counter()
rows = []
for path, blob in sorted(today.items()):
    if path != "README.md" and not result(path):
        continue
    said = list(quotes(path, text[blob]))
    own = [x[0] for _, s, _ in said if "](" not in s for x in numbers(s, True)]
    for k, s, to in said:
        found = numbers(s)
        if len(to) != 1 or not found:
            continue
        q = next(iter(to))
        count["quotes"] += 1
        for v, d, percent in dict.fromkeys(found):
            count["numbers"] += 1
            if stands(v, d, percent, have(today[q])):
                count["stand today"] += 1
                continue
            if stands(v, d, percent, own):
                count["own number"] += 1
                continue
            old = [(t, i) for i, t in main[key(q)].items() if i != today[q] and stands(v, d, percent, have(i))]
            early = [i for i in ever[key(q)] - set(main[key(q)]) if stands(v, d, percent, have(i))]
            kind = "main" if old else "unmerged" if early else "never"
            count[kind] += 1
            if kind != "never":
                ident = hashlib.sha256(f"{path} {q} {v}".encode()).hexdigest()[:8]
                rows.append([ident, path, k, q, f"{v:.{d}f}" + ("%" if percent else ""), kind, (max(old)[1] if old else sorted(early)[0])[:12], s])
for r in sorted(rows):
    out.writerow(r)
print(dict(count), "pages", len(pages), "pull requests with one page", len(one), file=sys.stderr)
