"""Draft Markdown for routine entries. Edit and commit the three public files separately."""

import argparse
import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "pr",
    "owner",
    "date",
    "track",
    "report",
    "question",
    "discovery_changed",
    "review_reason",
    "comparison",
    "forecast",
    "support",
    "replication",
    "sources",
    "use",
    "next",
}
STATUS = {
    "forecast": {"improved", "failed", "inconclusive", "untested", "not applicable"},
    "support": {"adequate", "insufficient", "unknown", "not applicable"},
    "replication": {
        "development",
        "same encounters",
        "independent encounters",
        "unknown",
        "not applicable",
    },
}


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"Duplicate key {k}")
        result[k] = v
    return result


def validate(record, path, known):
    if not isinstance(record, dict) or set(record) != FIELDS:
        raise ValueError("Check required fields in records/144.json")
    pr = record["pr"]
    if type(pr) != int or pr <= 0 or path.name != f"{pr}.json":
        raise ValueError("Use the positive PR number as filename")
    if record["discovery_changed"] is not False:
        raise ValueError("A changed discovery needs direct review and manual entries")
    for k in FIELDS - {"pr", "sources", "discovery_changed"}:
        value = record[k]
        if not isinstance(value, str) or not value.strip() or not value.isprintable():
            raise ValueError(f"Expected one nonempty line in {k}")
    date.fromisoformat(record["date"])
    if not re.fullmatch(r"@[a-zA-Z0-9-]+", record["owner"]):
        raise ValueError("Check owner handle")
    report = record["report"]
    target = (ROOT / report).resolve()
    if not (
        re.fullmatch(r"[a-zA-Z0-9_./-]+\.md", report)
        and not Path(report).is_absolute()
        and ".." not in Path(report).parts
        and target.is_relative_to(ROOT)
        and target.is_file()
    ):
        raise ValueError(f"Missing or invalid report {report}")
    for key, allowed in STATUS.items():
        if record[key] not in allowed:
            raise ValueError(f"Unknown {key}")
    ids = record["sources"]
    if (
        not isinstance(ids, list)
        or not all(isinstance(s, str) and s in known for s in ids)
        or len(set(ids)) != len(ids)
    ):
        raise ValueError("Expected distinct, unambiguous source IDs")
    if (not ids) != (record["use"] == "No new data or external material."):
        raise ValueError("Specify existing sources and use, or declare no material")


def source_ids(text):
    # Source headings include SP1, S-Schulz-2008 and GAL-OISST.
    # An ambiguous key cannot identify a credit. Leave other keys usable.
    headings = re.findall(
        r"^## ([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)*)(?= |$)", text, re.MULTILINE
    )
    return {key for key, count in Counter(headings).items() if count == 1}


def check_entries(pr, root=ROOT):
    """Check the PR link in the expected locations, without judging the text."""
    link = f"(https://github.com/DenisSergeevitch/whales2human/pull/{pr})"
    reviews = (root / "DISCOVERY_REVIEWS.md").read_text().splitlines()
    if not any(
        line.startswith("*Reviewed ") and line.partition("]")[2].startswith(link)
        for line in reviews
    ):
        raise ValueError(f"Missing review for #{pr} in DISCOVERY_REVIEWS.md")
    for name, section, column in (
        ("LOG.md", "Contributions", 4),
        ("SOURCES.md", "Use log", 2),
    ):
        text = (root / name).read_text()
        section_text = text.partition(f"## {section}\n")[2]
        block = re.split(r"^## ", section_text, maxsplit=1, flags=re.MULTILINE)[0]
        for line in block.splitlines():
            if re.match(r"^\| \d{4}-\d{2}-\d{2} \|", line):
                cells = re.split(r"(?<!\\)\|", line)
                if len(cells) > column and link in cells[column]:
                    break
        else:
            raise ValueError(f"Missing row for #{pr} in {name} under {section}")


def read(folder):
    known = source_ids((ROOT / "SOURCES.md").read_text())
    records = []
    for path in sorted(folder.glob("*.json")):
        try:
            record = json.loads(path.read_text(), object_pairs_hook=unique)
            validate(record, path, known)
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        records.append(record)
    if not records:
        raise ValueError("No contribution cards")
    return sorted(records, key=lambda r: (r["date"], r["pr"]))


def escape(text):
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", html.escape(text))


def render(records):
    print("Draft only. Review and commit all three entries and update the open track.")
    for r in records:
        pr = r["pr"]
        link = f"[#{pr}](https://github.com/DenisSergeevitch/whales2human/pull/{pr})"
        report = f"[{escape(r['track'])}]({r['report']})"
        date, owner = r["date"], r["owner"]
        sources = ", ".join(r["sources"])
        verdict = ", ".join(
            escape(r[k])
            for k in ("forecast", "support", "replication")
            if r[k] != "not applicable"
        )
        next_step = (verdict + ". " if verdict else "") + escape(r["next"])
        print("\nDISCOVERY_REVIEWS.md")
        print(
            f"*Reviewed {date} in {link}. No discovery changed. {escape(r['review_reason'])} {report}.*"
        )
        print("\nLOG.md")
        print(
            f"| {date} | {report} | {owner} | {link} | {escape(r['question'])} | "
            f"{escape(r['comparison'])} | {next_step} | {sources or 'None'} |"
        )
        print("\nSOURCES.md")
        use = (sources + ". " if sources else "") + escape(r["use"])
        print(f"| {date} | {owner} · {link} | {report} | {use} |")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    options = p.add_mutually_exclusive_group()
    options.add_argument("--check-entries", type=int, metavar="PR")
    options.add_argument("--records", type=Path, default=ROOT / "records")
    args = p.parse_args()
    try:
        if args.check_entries is None:
            render(read(args.records))
        else:
            check_entries(args.check_entries)
            print(f"Found all three PR links for #{args.check_entries}")
    except ValueError as exc:
        p.error(str(exc))
