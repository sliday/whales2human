"""Smoke-test public summaries and guide structure without executing README commands."""

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "experiments/README.md"
EXPECTED = {
    "dive.py": [
        "45 trips on 7 dates from 12 tags",
        "Correct: sound 42, earlier descent 43, within-tag expectation 26.24",
    ],
    "paired_starts.py": [
        "Within 250 ms: 3/4, farther: 0/15",
        "Same-file rotations: 0.98 expected.",
        "Within 300 ms: 3/8",
    ],
    "fourth.py": [
        "Caribbean: sharp 51/107, mild 34/1293",
        "matched 48/99 vs 12.00 expected",
    ],
}


def guide_errors(text, files=None):
    def present(path):
        return (
            path.exists()
            if files is None
            else path.relative_to(ROOT).as_posix() in files
        )

    section = ""
    fence = None
    shell = False
    errors = set()
    needed = {
        "Spectral entry test": "spectral_entry.py",
        "Paired opening test": "paired_opening.py",
    }
    # A short inline command can wrap before its arguments. Only join
    # a closed span, never a new paragraph or a fenced block.
    text = re.sub(
        r"(?<!`)(`[^`\n]* -I experiments/[^\n`]+)\n([^\n`]+`)(?!`)",
        r"\1 \2",
        text,
    )
    for line in text.splitlines():
        if fence:
            if line == fence:
                fence = None
                shell = False
                continue
            if line.startswith(("```", "~~~")):
                errors.add("Unexpected fence in " + section)
        elif line.startswith(("```", "~~~")):
            language = line[3:].strip()
            if language not in {"sh", "bash", "text"}:
                errors.add("Unexpected fence in " + section)
                continue
            fence = line[:3]
            shell = language in {"sh", "bash"}
            continue
        if line.startswith("## "):
            section = line[3:]
            if fence:
                errors.add("Heading inside shell block: " + section)
        # Inline examples still need a real script. Only shell blocks
        # can supply the required replay for a section.
        spans = [line] if fence else re.split(r"(`[^`]+`)", line)
        for index, span in enumerate(spans):
            for script in re.findall(r" -I experiments/([\w-]+\.py)", span):
                if not (shell or index % 2) or not present(
                    ROOT / "experiments" / script
                ):
                    errors.add("Unfenced or missing command: " + script)
                elif shell and needed.get(section) == script:
                    del needed[section]
        if not fence:
            for link in re.findall(r"\]\(([^)# ]+)(?:#[^)]*)?\)", line):
                if ":" not in link:
                    target = (ROOT / "experiments" / link).resolve()
                    if not target.is_relative_to(ROOT) or not present(target):
                        errors.add("Missing local link: " + link)
    if fence:
        errors.add("Unclosed code block")
    return errors | {"Missing command under " + s for s in needed}


def source_counts(text):
    # Same heading format as tools/cards.py. Keep counts so a third copy
    # of an already duplicated ID cannot slip through the base comparison.
    return Counter(
        re.findall(r"^## ([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)*)(?= |$)", text, re.MULTILINE)
    )


def source_errors(text, baseline=""):
    current = source_counts(text)
    if not current:
        return {"Missing source IDs in SOURCES.md"}
    previous = source_counts(baseline)
    errors = set()
    for key, count in sorted(current.items()):
        if count < 2:
            continue
        message = f"Repeated source ID {key} in SOURCES.md ({count} headings)"
        if count > previous[key]:
            errors.add(message)
        else:
            print("Already present on base:", message)
    return errors


def check(guide, base):
    for name, expected in EXPECTED.items():
        out = subprocess.check_output(
            [sys.executable, "-I", str(ROOT / "experiments" / name)],
            text=True,
            cwd=ROOT,
            timeout=30,
        )
        for item in expected:
            if item not in out:
                raise SystemExit(f"{name} missing {item!r}")
        print(name, "OK")
    problems = guide_errors(guide.read_text())
    if base and problems:
        original = subprocess.check_output(
            ["git", "show", f"{base}:{GUIDE}"], cwd=ROOT, text=True
        )
        files = subprocess.check_output(
            ["git", "ls-tree", "-r", "-t", "--name-only", base], cwd=ROOT, text=True
        ).splitlines()
        existing = guide_errors(original, set(files))
        for problem in sorted(existing & problems):
            print("Already present on base:", problem)
        problems -= existing
    if not problems:
        print("No new guide errors" if base else "Guide OK")
    baseline = ""
    if base:
        baseline = subprocess.check_output(
            ["git", "show", f"{base}:SOURCES.md"], cwd=ROOT, text=True
        )
    problems.update(source_errors((ROOT / "SOURCES.md").read_text(), baseline))
    if problems:
        raise SystemExit("\n".join(sorted(problems)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--guide", type=Path, default=ROOT / GUIDE)
    p.add_argument("--base", choices=["HEAD^1", "origin/main"])
    args = p.parse_args()
    check(args.guide, args.base)
