"""The programs and commands of the audit. Reads the text of the repository and runs nothing. From the top folder of a clean copy of main at bf37bffd4:

  python3 choose.py OUT.csv     every command, and every chosen program without one
  python3 choose.py --count     how many programs the first rule gives under other readings of its words

First rule. A program is chosen if it names loadmat, whosmat, prh1 or S06 and has "pitch" or "head" in quotes, or if it imports a
chosen program, directly or through any number of others. An import means a module in the same folder, or else the only file of that
name in the repository. #2647's own programs are left out.
Second rule, added after 220 runs. Also programs that load a chosen one by its path, or get its name in a published command, and what
imports those. tools/ is left out here. buzz_arrival.py and buzz-arrival/check.py are added by hand: they start another program by a
name that they put together.
Third rule, added after 818 runs. Programs that name one of the seven tables of the repository that already hold a wearer's angles, and an
angle, or import or load such a program. dominica.py and its test, which made two of the tables, are left out: tables.py does their work.
Fourth rule, added after the first three lists had run. Programs that name such a file and have "Aw", "Mw" or "roll" in quotes, and what
imports or loads them as in the second rule, as far as they are on none of the first three lists. tools/ is left out.
Fifth rule, a repair. The second rule misses a program that puts the path together from pieces, as in parents[1] / "scan-step" / "score.py".
These, and what imports or loads them, as far as they are on none of the other lists.
Sixth rule, a second repair, added when T-1307 turned out to be missing. A program can also keep the folder and the file name apart, as in
INCOMING = parents[1] / "incoming" and later INCOMING / "score.py", put the name together, as in f"{name}.py", or set the search path and
import a name that several folders have. So a program that loads, starts or imports by path is linked with every program whose folder name
and file name both stand in quotes in its text, wherever. Its own folder counts as named. As far as they are on none of the other lists.
Seventh rule, a third repair. The programs above, where a page starts them in a loop: for t in a1 a2; do python3 thirty/$t.py; done. Loops over
plain words are written out, and the commands that this adds are taken.
Eighth rule, after the review of 24 December 2026, 18:22 UTC. The programs above, where a page starts them as a module, python -m
experiments.buzz_braking, or by a variable that an earlier block of the page has set, "$P" $E/moved_again.py. And, for the programs that
still have no command, what a page gives in the running text or in a table, between backticks.
A command is a line of a code block in a Markdown file that names the program, as far as the next ; && || | or <, >. Variables set
in the block are filled in. For the second rule and for programs of the first without a command, commands.csv of #2118 counts too.
"""
import ast
import collections
import csv
import re
import shlex
import sys
from pathlib import Path

OWN = "experiments/nose-axis/", "experiments/posture-audit/"
READS, NAMES = r"loadmat|whosmat|prh1|S06", r"""["'](pitch|head)["']"""
LOADS = re.compile(r"spec_from_file_location|import_module|runpy|run_path|SourceFileLoader|__import__|exec\(|read_text\(|loader")
IMPORT = r"(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))"
TURNED = r"""["'](Aw|Mw|roll)["']"""
TABLES = r"retag_context\.csv|dialogue_motion\.csv|quorum-descent-rows\.tsv|ascent-061-minutes\.csv|ascent-061c-motion\.csv|departures-061\.csv|search-effort/motion\.csv|motion\.csv\.gz"
ANGLES = r"pitch|roll_\d|\bhead\b"
MAKERS = "experiments/galapagos-ocean/extensions/",
files = sorted(str(p) for p in Path(".").rglob("*") if p.is_file())
programs = [f for f in files if f.endswith(".py")]
text = {f: Path(f).read_text(errors="replace") for f in programs}
named = collections.defaultdict(list)
for f in programs:
    named[Path(f).stem].append(f)


def direct(reads=READS, names=NAMES):
    return {f for f, s in text.items() if re.search(reads, s) and re.search(names, s) and not f.startswith(OWN)}


def imports(f, where="", start=r"^\s*"):
    out = set()
    for m in re.finditer(start + IMPORT, text[f], re.M):
        for n in re.split(r"[, ]+", m[1] or m[2]):
            n = n.split(".")[-1]
            for g in named.get(n, []):
                if Path(g).parent == Path(f).parent or where == "any" or not where and len(named[n]) == 1:
                    out.add(g)
    return out


def spread(chosen, links, steps=99):
    """Adds the programs that lead to a chosen one, step by step."""
    chosen = set(chosen)
    for _ in range(steps):
        new = {f for f in programs if f not in chosen and links[f] & chosen}
        if not new:
            break
        chosen |= new
    return chosen


def blocks(page):
    now, kind = None, ""
    for line in page.splitlines():
        m = re.match(r"\s*(`{3,}|~{3,})\s*(\S*)", line)
        if m and now is None:
            now, kind = [], m[2].lower()
        elif m:
            if kind in ("", "sh", "bash", "shell", "console", "zsh", "text"):
                yield re.sub(r"\\\n\s*", " ", "\n".join(now)).splitlines()
            now = None
        elif now is not None:
            now.append(line)


LOOP = re.compile(r"(?m)(^|;)[ \t]*(?:\[[^\n]*?\][ \t]*&&[ \t]*)?for[ \t]+(\w+)[ \t]+in[ \t]+([^;\n]*)[;\n]\s*do\b((?:(?!\bfor[ \t]+\w+[ \t]+in\b)[\s\S])*?)(?<=[;\s])done\b")


def unrolled(block):
    """for x in a b; do ...; done written out, the inner loop first. A loop over files or over the output of a command loses its frame only"""
    def write(m):
        words = m[3].split()
        if any(x in m[3] for x in "$*`(") or not words:
            return f"{m[1]}\n{m[4]}\n"
        words = shlex.split(m[3])
        return m[1] + "\n" + "\n".join(re.sub(rf"\$\{{{m[2]}\}}|\${m[2]}(?!\w)", lambda _: w, m[4]) for w in words) + "\n"
    text = "\n".join(block)
    while LOOP.search(text):
        text = LOOP.sub(write, text)
    return text.splitlines()


def in_text(page):
    """the pieces between single backticks that start a program with arguments, each as a block of one line"""
    page = re.sub(r"(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1[^\n]*$", "", page)
    for m in re.findall(r"(?<!`)`([^`\n]+)`(?!`)", page):
        if re.match(r"(python[\d.]*|\"?\$\w+\"?|\S+\.py)\s", m) and ".py" in m:
            yield [m]


def published(chosen, loops=False, modules=False, keep=False, text=False):
    """program -> the argument lists that the pages give it. With modules, only those after -m. With keep, a variable
    in the program's own path may come from an earlier block of the page"""
    out = {}
    for page in (f for f in files if f.endswith(".md")):
        lasting = {}
        for block in map(unrolled if loops else list, (in_text if text else blocks)(Path(page).read_text(errors="replace"))):
            known, folder = {}, ""
            for line in block:
                try:
                    words = shlex.split(re.sub(r"(;|&&|\|\||\|)", r" \1 ", re.sub(r"^\s*\$ ", "", line).strip()), comments=True)
                except ValueError:
                    continue
                part, parts = [], []
                for x in words + [";"]:
                    if x in (";", "&&", "||", "|"):
                        parts.append(part)
                        part = []
                    else:
                        part.append(x)
                for q in parts:
                    while q and q[0] in ("export", "do", "then"):
                        q = q[1:]
                    while q and re.match(r"[A-Za-z_]\w*=", q[0]):
                        k, v = q[0].split("=", 1)
                        known[k], lasting[k], q = v, v, q[1:]
                    for _ in range(3):
                        q = [re.sub(r"\$\{?(\w+)\}?", lambda m: known.get(m[1], m[0]), x) for x in q]
                    if q[:1] == ["cd"] and len(q) > 1:
                        folder = q[1]
                        continue
                    j = q.index("-m") + 1 if modules and "-m" in q[:-1] else next((j for j, x in enumerate(q) if x.endswith(".py")), None)
                    if j is None or modules and q[j - 1] != "-m":
                        continue
                    x = q[j].removeprefix("./")
                    for _ in range(3 if keep else 0):
                        x = re.sub(r"\$\{?(\w+)\}?", lambda m: lasting.get(m[1], m[0]), x)
                    x = [x.replace(".", "/") + end for end in (".py", "/__main__.py")] if modules else [x]
                    f = next((y for z in x for y in (z, "experiments/" + z, folder + "/" + z, str(Path(page).parent / z)) if y in chosen), None)
                    if f:
                        given = []
                        for y in q[j + 1:]:
                            if re.match(r"[0-9&]*[<>]", y):
                                break
                            given.append(y)
                        if given not in out.setdefault(f, []):
                            out[f].append(given)
    return out


def first():
    chosen = spread(direct(), {f: imports(f) for f in programs})
    out = published(chosen)
    return chosen, [(f, a) for f in sorted(out) for a in out[f]]


def loads(pieces=False):
    """The links of the second rule, and the commands that they were read from."""
    earlier = collections.defaultdict(list)
    for r in csv.DictReader(open("experiments/compass-audit/commands.csv", newline="")):
        earlier[r["program"]].append(shlex.split(r["arguments"]))
    shown = published(set(programs))

    def by_name(f):
        out = set()
        words = re.sub(r"""["']\s*[/,]\s*["'](?=[\w/.-]*\.py["'])""", "/", text[f]) if pieces else text[f]
        for m in set(re.findall(r"([\w/.-]*?[\w-]+)\.py\b", words)) if LOADS.search(text[f]) else ():
            same = named.get(Path(m).name, [])
            if pieces and "/" in m.lstrip("./"):
                same = [g for g in same if g != f and g.endswith("/" + m.lstrip("./") + ".py")]
            out |= set([g for g in same if Path(g).parent == Path(f).parent] or [g for g in same if g.endswith(m.lstrip("./") + ".py")] or (same if len(same) == 1 else []))
        return out - {f}

    def handed(f):
        return {g for a in shown.get(f, []) + earlier.get(f, []) for x in a if x.endswith(".py") for g in named.get(Path(x).stem, [])}

    return {f: imports(f) | by_name(f) | handed(f) for f in programs}, shown, earlier


def second(chosen, commands):
    links, shown, earlier = loads()
    by_hand = {f for f in ("experiments/buzz_arrival.py", "experiments/buzz-arrival/check.py") if f in text}
    more = {f for f in spread(chosen | by_hand, links) - chosen if not f.startswith(OWN + ("tools/",))}
    had = {(f, tuple(a)) for f, a in commands}
    look = more | (chosen - {f for f, _ in commands})
    out = [(f, a) for f in sorted(look) for a in shown.get(f, []) + [a for a in earlier.get(f, []) if a not in shown.get(f, [])]]
    return more, [(f, a) for f, a in out if (f, tuple(a)) not in had]


def third():
    links = {f: imports(f) | {g for m in re.findall(r"([\w-]+)\.py[\"')]", text[f]) if LOADS.search(text[f]) for g in named.get(m, []) if Path(g).parent == Path(f).parent} - {f} for f in programs}
    readers = {f for f, s in text.items() if re.search(TABLES, s) and re.search(ANGLES, s) and not f.startswith(OWN + MAKERS)}
    readers = {f for f in spread(readers, links) if not f.startswith(OWN + MAKERS + ("tools/",))}
    shown = published(readers)
    return readers, [(f, a) for f in sorted(shown) for a in shown[f]]


def fourth(before):
    links, shown, earlier = loads()
    more = {f for f in spread(direct(names=TURNED), links) - before if not f.startswith(OWN + ("tools/",))}
    return more, [(f, a) for f in sorted(more) for a in shown.get(f, []) + [a for a in earlier.get(f, []) if a not in shown.get(f, [])]]


def fifth(before):
    links, shown, earlier = loads(pieces=True)
    more = {f for f in spread(before | direct(names=TURNED), links) - before if not f.startswith(OWN + MAKERS + ("tools/",))}
    return more, [(f, a) for f in sorted(more) for a in shown.get(f, []) + [a for a in earlier.get(f, []) if a not in shown.get(f, [])]]


def sixth(before):
    links, shown, earlier = loads(pieces=True)
    called = collections.defaultdict(set)
    for f in programs:
        called[Path(f).parent.name].add(str(Path(f).parent))

    def apart(f):
        if not (LOADS.search(text[f]) or re.search(r"subprocess|importlib|sys\.path", text[f])):
            return set()
        try:
            nodes = list(ast.walk(ast.parse(text[f])))
        except SyntaxError:
            return set()
        words = {n.value for n in nodes if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 200}
        names = {Path(w).stem for w in words if w.endswith(".py")}
        if re.search(r"""import_module|__import__|\}\.py["']|["']\.py["']""", text[f]):
            names |= {w.split(".")[-1] for w in words if re.fullmatch(r"[\w.]+", w)}
        for n in nodes:
            for m in [x.name for x in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []:
                same = named.get(m.split(".")[-1], [])
                if len(same) > 1 and not any(Path(g).parent == Path(f).parent for g in same):
                    names.add(m.split(".")[-1])
        near = {str(Path(f).parent)}.union(*(called.get(Path(w).name, set()) for w in words))
        return {g for n in names for g in named.get(n, []) if str(Path(g).parent) in near} - {f}

    links = {f: links[f] | apart(f) for f in programs}
    more = {f for f in spread(before | direct(names=TURNED), links) - before if not f.startswith(OWN + MAKERS + ("tools/",))}
    return more, [(f, a) for f in sorted(more) for a in shown.get(f, []) + [a for a in earlier.get(f, []) if a not in shown.get(f, [])]]


def seventh(chosen, commands):
    before, after, had = published(chosen), published(chosen, loops=True), {(f, tuple(a)) for f, a in commands}
    return [(f, a) for f in sorted(after) for a in after[f] if a not in before.get(f, []) and (f, tuple(a)) not in had]


def eighth(chosen, commands):
    had, out = {(f, tuple(a)) for f, a in commands}, []

    def add(shown):
        for f in sorted(shown):
            for a in shown[f]:
                if (f, tuple(a)) not in had:
                    had.add((f, tuple(a)))
                    out.append((f, a))

    add(published(chosen, loops=True, modules=True))
    add(published(chosen, loops=True, keep=True))
    add(published(chosen - {f for f, _ in had}, text=True, keep=True))
    return out


def count():
    links = {f: imports(f) for f in programs}
    say = lambda what, chosen: print(f"{len(chosen):5d}  {what}")
    say("name the files and an angle themselves", direct())
    say("as the audit counted: imports through any number of steps, same folder or the only file of that name", spread(direct(), links))
    say("imports through one step", spread(direct(), links, 1))
    say("imports through two steps", spread(direct(), links, 2))
    say("imports only from the same folder", spread(direct(), {f: imports(f, "same") for f in programs}))
    say("imports of any file of that name", spread(direct(), {f: imports(f, "any") for f in programs}))
    say("imports only at the start of a line", spread(direct(), {f: imports(f, start="^") for f in programs}))
    say("loadmat alone as the word for reading", spread(direct("loadmat"), links))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--count":
        sys.exit(count())
    chosen, one = first()
    more, two = second(chosen, one)
    readers, three = third()
    turned, four = fourth(chosen | more | readers)
    missed, five = fifth(chosen | more | readers | turned)
    apart, six = sixth(chosen | more | readers | turned | missed)
    everything = chosen | more | readers | turned | missed | apart
    seven = seventh(everything, one + two + three + four + five + six)
    eight = eighth(everything, one + two + three + four + five + six + seven)
    without = sorted(everything - {f for f, _ in one + two + three + four + five + six + seven + eight})
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id list program arguments".split())
        w.writerows([f"{i:04d}", 1, p, shlex.join(a)] for i, (p, a) in enumerate(one))
        w.writerows([f"{1000 + i:04d}", 2, p, shlex.join(a)] for i, (p, a) in enumerate(two))
        w.writerows([f"{2000 + i:04d}", 3, p, shlex.join(a)] for i, (p, a) in enumerate(three))
        w.writerows([f"{3000 + i:04d}", 4, p, shlex.join(a)] for i, (p, a) in enumerate(four))
        w.writerows([f"{4000 + i:04d}", 5, p, shlex.join(a)] for i, (p, a) in enumerate(five))
        w.writerows([f"{5000 + i:04d}", 6, p, shlex.join(a)] for i, (p, a) in enumerate(six))
        w.writerows([f"{6000 + i:04d}", 7, p, shlex.join(a)] for i, (p, a) in enumerate(seven))
        w.writerows([f"{7000 + i:04d}", 8, p, shlex.join(a)] for i, (p, a) in enumerate(eight))
        w.writerows(["", 1 if p in chosen else 2 if p in more else 3 if p in readers else 4 if p in turned else 5 if p in missed else 6, p, ""] for p in without)
    print(f"first rule: {len(chosen)} programs, {len(one)} commands of {len({f for f, _ in one})}")
    print(f"second rule: {len(more)} programs more, {len(two)} commands of {len({f for f, _ in two})}, some of them of the first rule")
    print(f"third rule: {len(readers)} programs, {len(three)} commands of {len({f for f, _ in three})}; {sum((f, a) in one + two for f, a in three)} commands are on the first two lists as well")
    print(f"fourth rule: {len(turned)} programs, {len(four)} commands of {len({f for f, _ in four})}")
    print(f"fifth rule: {len(missed)} programs, {len(five)} commands of {len({f for f, _ in five})}")
    print(f"sixth rule: {len(apart)} programs, {len(six)} commands of {len({f for f, _ in six})}")
    print(f"seventh rule: {len(seven)} commands of {len({f for f, _ in seven})} programs, {len({f for f, _ in seven} - {f for f, _ in one + two + three + four + five + six})} of which had none")
    print(f"eighth rule: {len(eight)} commands of {len({f for f, _ in eight})} programs, {len({f for f, _ in eight} - {f for f, _ in one + two + three + four + five + six + seven})} of which had none")
    print(f"without a published command: {len(without)} programs")
