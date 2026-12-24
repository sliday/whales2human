"""Which logged studies may depend on a dataset error? Read-only. Standard library only, Python 3.11+.

    python3 -I tools/affected.py CORRECTION.json [--notes NOTES.csv] [--all]

Reads the use log of SOURCES.md and, if given, notes that name the recordings and fields of single results.
AFFECTED      a note names a wrong recording and a wrong field, or a quantity derived from one, such as a turn
NOT AFFECTED  a note names all recordings of a result or all its fields, and the correction lists each of them as sound
UNKNOWN       everything else, including every study without a note. The log alone never clears a study.
It runs no study and changes no file. See tools/affected.md."""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEEDED = ("name", "evidence", "source", "recordings", "wrong_fields")
OPEN = "and-others"                      # in a note: the list is not complete


def plain(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def has(word, text):
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(word)}(?![A-Za-z0-9-])", text) is not None


def load_correction(path):
    c = json.loads(Path(path).read_text(encoding="utf-8"))
    missing = [k for k in NEEDED if not c.get(k)]
    if missing:
        raise ValueError(f"{path}: missing {missing}")
    twice = [k for k in c.get("sound_recordings", {}) if named(k, c["recordings"])]
    if twice:
        raise ValueError(f"{path}: wrong and sound at once: {twice}")
    return c


def named(name, listed):
    """The recording of `listed` that a name or the name of a movement file means, or None."""
    short = re.sub(r"prh\d*(mat)?$", "", plain(name))
    return next((key for key, others in listed.items() if short in map(plain, (key, *others))), None)


def use_log(text):
    """(line number, PR numbers, last column) of each row of the use log."""
    lines = text.split("\n")
    head = next((i for i, l in enumerate(lines) if l.startswith("| Date | Owner and PR |")), None)
    if head is None:
        raise ValueError("SOURCES.md: use log not found")
    out = []
    for n, line in enumerate(lines[head + 2:], head + 3):
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) < 3:
            raise ValueError(f"SOURCES.md:{n}: broken row")
        out.append((n, sorted({int(p) for p in re.findall(r"/pull/(\d+)", cells[1])}), cells[-1]))
    return out


def judge(note, c):
    """Status and reason of one noted result."""
    tapes, fields = note["recordings"].split(), note["fields"].split()
    hit = {named(t, c["recordings"]) for t in tapes} - {None}
    hit = sorted(hit | {key for key in c["recordings"] for t in tapes if plain(key) in plain(t)})     # also within a path
    strange = sorted({t for t in tapes if t != OPEN and not named(t, c.get("sound_recordings", {}))})
    wrong = sorted(set(fields) & {*c["wrong_fields"], *c.get("derived_fields", ())})
    unclear = sorted(set(fields) - {OPEN, *wrong, *c.get("sound_fields", ())})
    if hit and wrong:
        return "AFFECTED", f"uses {', '.join(wrong)} of {', '.join(hit)}"
    if fields and OPEN not in fields and not wrong and not unclear:
        return "NOT AFFECTED", f"reads only {' '.join(fields)}"
    if tapes and OPEN not in tapes and not hit and not strange:
        return "NOT AFFECTED", "uses only recordings listed as sound"
    doubts = ([] if hit else strange) + ([] if wrong else unclear)
    gaps = [n for n, v, h in (("recordings", tapes, hit), ("fields", fields, wrong)) if not h and (not v or OPEN in v)]
    why = [f"the correction does not say whether {', '.join(doubts)} is sound"] if doubts else []
    return "UNKNOWN", "; ".join(why + ([f"note does not give all {' and '.join(gaps)}"] if gaps else []))


def candidates(c, log, notes):
    """Rows (status, PR, result, reason, link, note or None). Notes first, then PRs of the log without a note."""
    out, noted = [], set()
    for note in notes:
        if note["source"] != c["source"]:
            continue
        if not note["pr"].isdigit() or not note["result"].strip() or not note["link"].strip():
            raise ValueError(f"note needs a PR number, a result and a link: {note}")
        noted.add(int(note["pr"]))
        status, reason = judge(note, c)
        out.append((status, int(note["pr"]), note["result"], reason, note["link"], note))
    seen = {}
    for n, prs, text in log:
        if has(c["source"], text):
            for pr in prs or [-n]:            # a row without a PR stays an entry of its own
                seen.setdefault(pr, []).append((n, text))
    for pr, rows in seen.items():
        text = " ".join(t for _, t in rows)
        tapes = [k for k, o in c["recordings"].items() if any(has(a, text) for a in (k, *o))]
        words = [w for w in (*c["wrong_fields"], *c.get("derived_fields", ()), *c.get("words", ())) if has(w, text)]
        hint = "; ".join(s for s in (f"names {', '.join(tapes)}" if tapes else "", f"says {', '.join(words)}" if words else "") if s)
        reason = (hint or "names only the source") + ("; other results of this PR have no note" if pr in noted else "")
        out.append(("UNKNOWN", pr, "", reason, f"SOURCES.md:{rows[0][0]}", None))
    order = {"AFFECTED": 0, "UNKNOWN": 1, "NOT AFFECTED": 2}
    rank = lambda r: (order[r[0]], -("names " in r[3] and "names only" not in r[3]) - ("says " in r[3]), r[1])
    return sorted(out, key=rank)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("correction")
    p.add_argument("--notes", help="CSV with the recordings and fields of single results")
    p.add_argument("--sources", default=ROOT / "SOURCES.md")
    p.add_argument("--all", action="store_true", help="also list studies of which the log names only the source")
    a = p.parse_args()
    c = load_correction(a.correction)
    notes = list(csv.DictReader(Path(a.notes).read_text(encoding="utf-8").splitlines())) if a.notes else []
    rows = candidates(c, use_log(Path(a.sources).read_text(encoding="utf-8")), notes)
    print(f"{c['name']}. Evidence: {c['evidence']}")
    bare = 0
    for status, pr, result, reason, link, note in rows:
        if reason.startswith("names only the source") and not a.all:
            bare += 1
            continue
        print(f"{status:13s} {'#' + str(pr) if pr > 0 else 'no PR':6s} {result + ': ' if result else ''}{reason} [{link}]")
        if note and note.get("verdict"):
            print(f"{'':21s}rerun: {note['original']} -> {note['rerun']}, {note['verdict']} [{note['rerun_link']}]")
    count = {s: sum(r[0] == s for r in rows) for s in ("AFFECTED", "UNKNOWN", "NOT AFFECTED")}
    print(", ".join(f"{n} {s.lower()}" for s, n in count.items()) + (f". {bare} of the unknown name only {c['source']}, list them with --all" if bare else ""))


if __name__ == "__main__":
    main()
