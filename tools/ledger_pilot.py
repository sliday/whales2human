"""Pilot per-PR ledger fragments, PR hygiene audit, and read-only conflict preflight (#434).

Standard library only (Python 3.11+). Designed to eliminate repeated append-only
merge conflicts in DISCOVERY_REVIEWS.md, LOG.md, SOURCES.md,
theories/failed/README.md, and experiments/README.md while preserving a single
readable combined history (same generated-block pattern as
assets/progress_bar.py).

Subcommands:
    validate  Validate per-PR fragments under records/{reviews,log,sources,failed,experiments}/<PR>.md
    build     Deterministically compile fragments into marked ledger/index blocks (--check for CI)
    preflight Read-only merge simulation against base ref + branch-only drift check
    audit     Read-only PR hygiene check (required ledger rows, column counts, placement, local links)
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PR_FILE_RE = re.compile(r"^(\d+)\.md$")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
OWNER_RE = re.compile(r"@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?")
INLINE_LINK_RE = re.compile(r"\]\(([^)]+)\)")
REF_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)", re.MULTILINE)


def extract_markdown_targets(text: str) -> list[str]:
    """Extract link destinations from inline links (stripping titles/anchors) and ref definitions."""
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`]*`", "", cleaned)
    targets: list[str] = []
    for raw in INLINE_LINK_RE.findall(cleaned):
        dest = raw.strip()
        if dest.startswith("<"):
            end = dest.find(">")
            dest = dest[1:end] if end != -1 else dest[1:]
        else:
            dest = dest.split()[0] if dest.split() else ""
        dest = dest.split("#", 1)[0].strip()
        if dest:
            targets.append(dest)
    for raw in REF_DEF_RE.findall(cleaned):
        dest = raw.strip().strip("<>").split("#", 1)[0].strip()
        if dest:
            targets.append(dest)
    return targets

SHARED_LEDGERS = frozenset({
    "DISCOVERY_REVIEWS.md",
    "LOG.md",
    "SOURCES.md",
    "experiments/README.md",
    "theories/current/README.md",
    "theories/failed/README.md",
})

FRAGMENT_KINDS = ("reviews", "log", "sources", "failed", "experiments")

TABLE_SPECS = {
    "log": {
        "target": "LOG.md",
        "start": "<!-- ledger-pilot:log:start -->",
        "end": "<!-- ledger-pilot:log:end -->",
        "columns": 8,
        "require_date": True,
        "require_owner": True,
        "require_pr_ref": True,
        "heading": "### Compiled contribution entries",
        "header": "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n| --- | --- | --- | --- | --- | --- | --- | --- |",
        "insert_before_markers": (),
    },
    "sources": {
        "target": "SOURCES.md",
        "start": "<!-- ledger-pilot:sources:start -->",
        "end": "<!-- ledger-pilot:sources:end -->",
        "columns": 4,
        "require_date": True,
        "require_owner": True,
        "require_pr_ref": True,
        "heading": "### Compiled source-use entries",
        "header": "| Date | Owner and PR | Work | Sources and use |\n| --- | --- | --- | --- |",
        "insert_before_markers": ("For a new entry use the date,", "## Which recordings overlap"),
    },
    "reviews": {
        "target": "DISCOVERY_REVIEWS.md",
        "start": "<!-- ledger-pilot:reviews:start -->",
        "end": "<!-- ledger-pilot:reviews:end -->",
        "columns": None,
        "require_date": True,
        "require_owner": False,
        "require_pr_ref": True,
        "heading": None,
        "header": None,
        "insert_before_markers": (),
    },
    "failed": {
        "target": "theories/failed/README.md",
        "start": "<!-- ledger-pilot:failed:start -->",
        "end": "<!-- ledger-pilot:failed:end -->",
        "columns": 3,
        "require_date": False,
        "require_owner": False,
        "require_pr_ref": False,
        "heading": "### Compiled failed-theory entries",
        "header": "| Claim we set aside | What defeated it | What to preserve |\n| --- | --- | --- |",
        "insert_before_markers": ("[Live questions](../current/)",),
    },
    "experiments": {
        "target": "experiments/README.md",
        "start": "<!-- ledger-pilot:experiments:start -->",
        "end": "<!-- ledger-pilot:experiments:end -->",
        "columns": None,
        "require_date": False,
        "require_owner": False,
        "require_pr_ref": True,
        "heading": None,
        "header": None,
        "insert_before_markers": (),
    },
}


def split_markdown_row(line: str) -> list[str]:
    """Split a single Markdown table row into cells, respecting escaped pipes."""
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return []
    inner = stripped[1:-1]
    cells: list[str] = []
    buf: list[str] = []
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            buf.append(ch)
            escaped = True
        elif ch == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def discover_fragments(records_dir: Path, kind: str) -> list[tuple[int, Path]]:
    subdir = records_dir / kind
    if not subdir.exists():
        return []
    found: list[tuple[int, Path]] = []
    for path in sorted(subdir.iterdir()):
        if path.name.startswith(".") or path.name == "README.md":
            continue
        m = PR_FILE_RE.match(path.name)
        if not m:
            raise ValueError(f"Invalid fragment filename (expected <PR_NUMBER>.md): {path}")
        found.append((int(m.group(1)), path))
    found.sort(key=lambda item: item[0])
    return found


def validate_fragment(kind: str, pr_num: int, path: Path) -> list[str]:
    spec = TABLE_SPECS[kind]
    errors: list[str] = []
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return [f"{path}: empty fragment"]
    if spec["require_date"] and not DATE_RE.search(text):
        errors.append(f"{path}: missing YYYY-MM-DD date")
    pr_url_token = f"/pull/{pr_num}"
    pr_short_token = f"#{pr_num}"
    if spec["require_pr_ref"] and pr_url_token not in text and pr_short_token not in text:
        errors.append(f"{path}: missing PR reference (#{pr_num} or /pull/{pr_num})")
    if spec["require_owner"] and not OWNER_RE.search(text):
        errors.append(f"{path}: missing @owner handle")

    expected_cols = spec["columns"]
    if expected_cols is not None:
        lines = [ln for ln in text.splitlines() if ln.strip()]
        if len(lines) != 1 or not (lines[0].strip().startswith("|") and lines[0].strip().endswith("|")):
            errors.append(f"{path}: expected single Markdown table row starting and ending with '|'")
        else:
            cells = split_markdown_row(lines[0])
            if len(cells) != expected_cols:
                errors.append(
                    f"{path}: expected {expected_cols} columns for {kind} table, got {len(cells)}"
                )
    elif kind == "experiments":
        first = text.splitlines()[0].strip()
        if not first.startswith("## "):
            errors.append(f"{path}: experiments fragment must start with a '## ' section heading")
    return errors


def cmd_validate(root: Path, records_dir: Path) -> int:
    all_errors: list[str] = []
    total = 0
    for kind in FRAGMENT_KINDS:
        try:
            frags = discover_fragments(records_dir, kind)
        except ValueError as exc:
            all_errors.append(str(exc))
            continue
        for pr_num, path in frags:
            total += 1
            all_errors.extend(validate_fragment(kind, pr_num, path))
    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"Validated {total} ledger fragment(s): OK")
    return 0


def compile_block(kind: str, fragments: list[tuple[int, Path]]) -> str:
    spec = TABLE_SPECS[kind]
    start_marker = spec["start"]
    end_marker = spec["end"]
    body_parts = [path.read_text(encoding="utf-8").strip() for _, path in fragments]
    if spec["columns"] is None:
        body = "\n\n".join(body_parts)
        return f"{start_marker}\n{body}\n{end_marker}" if body else f"{start_marker}\n{end_marker}"
    rows = "\n".join(body_parts)
    heading = spec["heading"]
    header = spec["header"]
    return f"{start_marker}\n{heading}\n\n{header}\n{rows}\n{end_marker}"


def update_marked_file(target: Path, kind: str, block: str, check_only: bool) -> bool:
    spec = TABLE_SPECS[kind]
    start_marker = spec["start"]
    end_marker = spec["end"]
    original = target.read_text(encoding="utf-8")

    if start_marker in original and end_marker in original:
        pre, rest = original.split(start_marker, 1)
        _, post = rest.split(end_marker, 1)
        updated = f"{pre}{block}{post}"
    else:
        inserted = False
        for marker in spec["insert_before_markers"]:
            idx = original.find(marker)
            if idx != -1:
                prefix = original[:idx].rstrip("\n")
                suffix = original[idx:]
                updated = f"{prefix}\n\n{block}\n\n{suffix}"
                inserted = True
                break
        if not inserted:
            prefix = original.rstrip("\n")
            updated = f"{prefix}\n\n{block}\n"

    if updated == original:
        return False
    if not check_only:
        target.write_text(updated, encoding="utf-8")
    return True


def cmd_build(root: Path, records_dir: Path, check_only: bool) -> int:
    if cmd_validate(root, records_dir) != 0:
        return 1
    changed: list[str] = []
    for kind in FRAGMENT_KINDS:
        frags = discover_fragments(records_dir, kind)
        if not frags:
            continue
        rel_target = TABLE_SPECS[kind]["target"]
        target = root / rel_target
        if not target.exists():
            print(f"ERROR: target ledger missing: {target}", file=sys.stderr)
            return 1
        block = compile_block(kind, frags)
        if update_marked_file(target, kind, block, check_only=check_only):
            changed.append(rel_target)
    if check_only:
        if changed:
            print(f"OUT OF SYNC: {', '.join(changed)}", file=sys.stderr)
            return 1
        print("Compiled ledgers are up to date.")
        return 0
    if changed:
        print(f"Updated: {', '.join(changed)}")
    else:
        print("No ledger changes needed.")
    return 0


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def branch_non_ledger_blobs(root: Path, base: str, tip: str) -> dict[str, str]:
    """Return {path: tip_blob_oid_or_DELETED} for non-ledger files changed on tip since merge-base(base, tip)."""
    mb = run_git(root, ["merge-base", base, tip])
    if mb.returncode != 0:
        raise RuntimeError(f"git merge-base {base} {tip} failed: {mb.stderr.strip()}")
    merge_base = mb.stdout.strip()
    diff = run_git(root, ["diff", "--raw", "--no-renames", "-z", merge_base, tip])
    if diff.returncode != 0:
        raise RuntimeError(f"git diff failed: {diff.stderr.strip()}")
    tokens = diff.stdout.split("\0")
    result: dict[str, str] = {}
    i = 0
    while i + 1 < len(tokens):
        meta = tokens[i]
        path = tokens[i + 1]
        i += 2
        if not meta or not path or path in SHARED_LEDGERS:
            continue
        parts = meta.lstrip(":").split()
        new_sha = parts[3]
        status = parts[4]
        result[path] = "DELETED" if status == "D" else new_sha
    return result


def cmd_preflight(root: Path, base: str, head: str, prior_head: str | None) -> int:
    """Read-only merge simulation using git merge-tree --write-tree."""
    res = run_git(root, ["merge-tree", "--write-tree", "--name-only", base, head])
    if res.returncode == 0:
        print(f"CLEAN MERGE: {head} merges cleanly into {base} (zero conflicts).")
        conflicts: list[str] = []
    elif res.returncode == 1:
        lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        conflicts = []
        for ln in lines[1:]:
            if ln.startswith("CONFLICT ") or ln.startswith("Auto-merging "):
                continue
            if "\t" in ln or " " in ln:
                continue
            conflicts.append(ln)
        ledger_conflicts = [p for p in conflicts if p in SHARED_LEDGERS]
        research_conflicts = [p for p in conflicts if p not in SHARED_LEDGERS]
        print(f"CONFLICTS DETECTED ({len(conflicts)} total):")
        print(f"  Shared ledgers ({len(ledger_conflicts)}): {', '.join(ledger_conflicts) or 'none'}")
        print(f"  Research/other ({len(research_conflicts)}): {', '.join(research_conflicts) or 'none'}")
        if ledger_conflicts and not research_conflicts:
            print("  Classification: LEDGER-ONLY CONFLICT (research files unaffected).")
    else:
        print(f"ERROR running git merge-tree: {res.stderr.strip()}", file=sys.stderr)
        return 2

    if prior_head:
        try:
            prior_blobs = branch_non_ledger_blobs(root, base, prior_head)
            head_blobs = branch_non_ledger_blobs(root, base, head)
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        drifted = sorted(
            p for p in (set(prior_blobs) | set(head_blobs))
            if prior_blobs.get(p) != head_blobs.get(p)
        )
        if drifted:
            print(f"RECONCILIATION DRIFT: branch non-ledger files changed since {prior_head}: {', '.join(drifted)}")
            return 1
        print(
            f"RECONCILIATION VERIFIED: all {len(head_blobs)} branch non-ledger file(s) "
            f"byte-identical to {prior_head} (unrelated {base} changes ignored)."
        )

    return 1 if conflicts else 0


REVIEW_DATE_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\s*)?(?:Reviewed\s+)?\d{4}-\d{2}-\d{2}\b"
)
ANY_PR_REF_RE = re.compile(
    r"\[(?:PR\s*)?#(\d+)\]\([^)]+/pull/\1\b[^)]*\)|https?://github\.com/[^\s)]+/pull/(\d+)\b|\[(?:PR\s*)?#(\d+)\]|(?<![\w/])#(\d+)\b"
)


def leading_review_pr(line: str) -> int | None:
    """Return the first PR number on a dated DISCOVERY_REVIEWS line, or None."""
    if not REVIEW_DATE_LINE_RE.match(line):
        return None
    m = ANY_PR_REF_RE.search(line)
    if not m:
        return None
    for grp in m.groups():
        if grp is not None:
            return int(grp)
    return None


def is_gfm_separator(line: str, expected_cols: int) -> bool:
    """Return True if line is a GFM table separator row with expected_cols columns."""
    sep_cols = split_markdown_row(line)
    return len(sep_cols) == expected_cols and all(re.fullmatch(r":?-{3,}:?", c) for c in sep_cols)


def is_in_valid_gfm_table(lines: list[str], row_idx: int, expected_cols: int) -> bool:
    """Walk up contiguous pipe lines from row_idx and require a GFM header + separator with expected_cols."""
    top = row_idx
    while top > 0 and lines[top - 1].strip().startswith("|"):
        top -= 1
    if row_idx < top + 2:
        return False
    hdr_cols = split_markdown_row(lines[top])
    if len(hdr_cols) != expected_cols:
        return False
    return is_gfm_separator(lines[top + 1], expected_cols)


def cmd_audit(root: Path, pr_num: int, base: str | None) -> int:
    """Read-only PR hygiene audit for required ledger rows, column counts, placement, and optional local links."""
    errors: list[str] = []
    pr_url = f"/pull/{pr_num}"
    pr_pat = re.compile(rf"(?:/pull/{pr_num}\b|\[#{pr_num}\]|\[PR #{pr_num}\]|(?<![\w/])#{pr_num}\b)")

    merge_base: str | None = None
    if base:
        mb = run_git(root, ["merge-base", base, "HEAD"])
        if mb.returncode != 0:
            errors.append(f"could not resolve --base ref '{base}': {mb.stderr.strip()}")
        else:
            merge_base = mb.stdout.strip()

    # 1. DISCOVERY_REVIEWS.md (match only the leading PR link of a review entry, not later citations)
    dr_path = root / "DISCOVERY_REVIEWS.md"
    if not dr_path.exists():
        errors.append("DISCOVERY_REVIEWS.md missing")
    else:
        dr_hits = []
        for ln in dr_path.read_text(encoding="utf-8").splitlines():
            if leading_review_pr(ln) == pr_num:
                dr_hits.append(ln)
        if len(dr_hits) != 1:
            errors.append(f"DISCOVERY_REVIEWS.md: expected 1 entry led by PR #{pr_num}, found {len(dr_hits)}")

    # 2. LOG.md (match PR column 4 only in Contributions table, require 8 columns & valid GFM table block;
    #    also validate any Open tracks row for this PR if present)
    t_pat = re.compile(rf"\bT-{pr_num}\b")
    log_path = root / "LOG.md"
    if not log_path.exists():
        errors.append("LOG.md missing")
    else:
        log_txt = log_path.read_text(encoding="utf-8")
        contrib_idx = log_txt.find("## Contributions")
        open_idx = log_txt.find("## Open tracks")
        if open_idx != -1 and contrib_idx != -1 and open_idx < contrib_idx:
            open_lines = log_txt[open_idx:contrib_idx].splitlines()
            for oidx, oln in enumerate(open_lines):
                if not oln.strip().startswith("|"):
                    continue
                ocols = split_markdown_row(oln)
                matched = (
                    (len(ocols) >= 1 and t_pat.search(ocols[0]))
                    or (len(ocols) >= 4 and pr_pat.search(ocols[3]))
                    or (len(ocols) != 4 and (t_pat.search(oln) or pr_pat.search(oln)))
                )
                if not matched:
                    continue
                if len(ocols) != 4:
                    errors.append(f"LOG.md: Open tracks row for PR #{pr_num} has {len(ocols)} columns (expected 4)")
                if not is_in_valid_gfm_table(open_lines, oidx, 4):
                    errors.append(f"LOG.md: Open tracks row for PR #{pr_num} is detached from the table (block has no 4-column GFM header/separator)")
        contrib_txt = log_txt[contrib_idx:] if contrib_idx != -1 else log_txt
        contrib_lines = contrib_txt.splitlines()
        log_rows = []
        for idx, ln in enumerate(contrib_lines):
            if not ln.strip().startswith("|"):
                continue
            cols = split_markdown_row(ln)
            if len(cols) >= 4 and pr_pat.search(cols[3]):
                log_rows.append((idx, cols))
        if len(log_rows) != 1:
            errors.append(f"LOG.md: expected 1 Contributions row with PR #{pr_num} in the PR column, found {len(log_rows)}")
        else:
            row_idx, row_cols = log_rows[0]
            if len(row_cols) != 8:
                errors.append(f"LOG.md: PR #{pr_num} row has {len(row_cols)} columns (expected 8)")
            if not is_in_valid_gfm_table(contrib_lines, row_idx, 8):
                errors.append(f"LOG.md: PR #{pr_num} row is detached from the table (block has no 8-column GFM header/separator)")

    # 3. SOURCES.md (match Owner and PR column 2 only inside ## Use log, require 4 columns & valid GFM table block)
    src_path = root / "SOURCES.md"
    if not src_path.exists():
        errors.append("SOURCES.md missing")
    else:
        src_txt = src_path.read_text(encoding="utf-8")
        ov_idx = src_txt.find("## Which recordings overlap")
        use_log_txt = src_txt[:ov_idx] if ov_idx != -1 else src_txt
        use_log_lines = use_log_txt.splitlines()
        src_rows = []
        for idx, ln in enumerate(use_log_lines):
            if not ln.strip().startswith("|"):
                continue
            cols = split_markdown_row(ln)
            if len(cols) >= 2 and pr_pat.search(cols[1]):
                src_rows.append((idx, cols))
        if len(src_rows) != 1:
            errors.append(f"SOURCES.md: expected 1 Use log row with PR #{pr_num} in Owner and PR column before '## Which recordings overlap', found {len(src_rows)}")
        else:
            row_idx, row_cols = src_rows[0]
            if len(row_cols) != 4:
                errors.append(f"SOURCES.md: PR #{pr_num} row has {len(row_cols)} columns (expected 4)")
            if not is_in_valid_gfm_table(use_log_lines, row_idx, 4):
                errors.append(f"SOURCES.md: PR #{pr_num} row is detached from the table (block has no 4-column GFM header/separator)")

    # 4. If base is supplied, check branch-changed non-ledger Markdown files for broken local links
    #    and validate every pipe row in any modified index table (failed, current, discoveries)
    index_table_cols = {
        "theories/failed/README.md": 3,
        "theories/current/README.md": 2,
        "discoveries/README.md": 4,
    }
    if merge_base:
        diff = run_git(root, ["diff", "--name-only", merge_base, "HEAD"])
        if diff.returncode != 0:
            errors.append(f"git diff against '{base}' failed: {diff.stderr.strip()}")
        else:
            changed_files = [ln.strip() for ln in diff.stdout.splitlines() if ln.strip()]
            for rel in changed_files:
                if rel in index_table_cols:
                    expected_cols = index_table_cols[rel]
                    flines = (root / rel).read_text(encoding="utf-8").splitlines()
                    fidx = 0
                    while fidx < len(flines):
                        if not flines[fidx].strip().startswith("|"):
                            fidx += 1
                            continue
                        b_start = fidx
                        while fidx < len(flines) and flines[fidx].strip().startswith("|"):
                            fidx += 1
                        b_end = fidx
                        has_valid_header = (
                            b_end - b_start >= 2
                            and len(split_markdown_row(flines[b_start])) == expected_cols
                            and is_gfm_separator(flines[b_start + 1], expected_cols)
                        )
                        if not has_valid_header:
                            for ridx in range(b_start, b_end):
                                cols = split_markdown_row(flines[ridx])
                                if len(cols) != expected_cols:
                                    errors.append(f"{rel}: line {ridx + 1} has {len(cols)} columns (expected {expected_cols})")
                                errors.append(f"{rel}: line {ridx + 1} row is detached from the table (block has no {expected_cols}-column GFM header/separator)")
                        else:
                            for ridx in range(b_start + 2, b_end):
                                cols = split_markdown_row(flines[ridx])
                                if len(cols) != expected_cols:
                                    errors.append(f"{rel}: line {ridx + 1} has {len(cols)} columns (expected {expected_cols})")
                if rel in SHARED_LEDGERS or not rel.endswith(".md"):
                    continue
                md_path = root / rel
                if not md_path.exists():
                    continue
                for target in extract_markdown_targets(md_path.read_text(encoding="utf-8")):
                    if target.startswith(("http://", "https://", "mailto:")):
                        continue
                    resolved = (md_path.parent / target).resolve()
                    if not resolved.is_relative_to(root) or not resolved.exists():
                        errors.append(f"{rel}: broken relative link '{target}'")

    if errors:
        for err in errors:
            print(f"AUDIT FAIL: {err}", file=sys.stderr)
        return 1
    if base:
        print(f"AUDIT PASS: PR #{pr_num} ledger entries, column counts, placement, and local links OK.")
    else:
        print(f"AUDIT PASS: PR #{pr_num} ledger entries, column counts, and placement OK (local link scan skipped; pass --base to enable).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Per-PR ledger fragment pilot, PR audit, and read-only conflict preflight.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--records-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="Validate per-PR ledger/index fragments.")

    p_build = sub.add_parser("build", help="Compile per-PR fragments into combined ledgers and indexes.")
    p_build.add_argument("--check", action="store_true", help="Exit nonzero if compiled files are out of sync.")

    p_pre = sub.add_parser("preflight", help="Simulate merging base into head without touching working tree.")
    p_pre.add_argument("--base", default="main")
    p_pre.add_argument("--head", default="HEAD")
    p_pre.add_argument("--prior-head", default=None, help="Verify branch non-ledger files are byte-identical to this ref.")

    p_aud = sub.add_parser("audit", help="Read-only PR hygiene check for ledger rows, column counts, placement, and local links.")
    p_aud.add_argument("--pr", type=int, required=True, help="Pull request number to audit.")
    p_aud.add_argument("--base", default=None, help="Optional base ref to check branch Markdown links and failed-index columns.")

    args = parser.parse_args()
    root = args.root.resolve()
    records_dir = (args.records_dir or (root / "records")).resolve()

    if args.cmd == "validate":
        return cmd_validate(root, records_dir)
    if args.cmd == "build":
        return cmd_build(root, records_dir, check_only=args.check)
    if args.cmd == "preflight":
        return cmd_preflight(root, args.base, args.head, args.prior_head)
    if args.cmd == "audit":
        return cmd_audit(root, args.pr, args.base)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
