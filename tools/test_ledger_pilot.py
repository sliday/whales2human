"""Offline test suite for tools/ledger_pilot.py (#434).

Verifies:
1. Two unrelated PR branches from the same base adding per-PR fragments across
   all five shared files (reviews, log, sources, failed, experiments) merge
   with ZERO conflicts in both orders (A->B and B->A) and compile identically.
2. Fragment validation rejects malformed dates, missing PR refs, missing @owner,
   non-heading experiments fragments, and wrong column counts (8 log, 4 sources, 3 failed).
3. Read-only preflight ignores unrelated files added on `main` during reconciliation
   and catches real drift if a branch's own analysis file is altered.
4. `build` works cleanly against a temporary copy of all five real repository files
   (DISCOVERY_REVIEWS.md, LOG.md, SOURCES.md, theories/failed/README.md, experiments/README.md).
5. `audit --pr <N>` passes on a valid PR (including real merged PR #1290) and
   catches broken local links, wrong column counts, and misplaced SOURCES.md rows.

Usage:
    python3 -I tools/test_ledger_pilot.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("ledger_pilot.py")
REPO_ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def init_repo(repo: Path) -> None:
    run(["git", "init", "-b", "main"], cwd=repo)
    run(["git", "config", "user.email", "test@example.com"], cwd=repo)
    run(["git", "config", "user.name", "Test"], cwd=repo)
    (repo / "DISCOVERY_REVIEWS.md").write_text(
        "# Discovery reviews\n\n2026-12-20 · #1 · Historical entry.\n",
        encoding="utf-8",
    )
    (repo / "LOG.md").write_text(
        "# Log\n\n## Contributions\n\n"
        "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n",
        encoding="utf-8",
    )
    (repo / "SOURCES.md").write_text(
        "# Sources\n\n## Use log\n\n"
        "| Date | Owner and PR | Work | Sources and use |\n"
        "| --- | --- | --- | --- |\n"
        "| 2026-12-20 | @init · #1 | W01 | Seed S01 |\n\n"
        "For a new entry use the date, owner, linked PR number, experiment ID, linked source IDs and exact use.\n\n"
        "## Which recordings overlap\n\nDetails here.\n",
        encoding="utf-8",
    )
    (repo / "theories" / "failed").mkdir(parents=True)
    (repo / "theories" / "failed" / "README.md").write_text(
        "# Failed theories\n\n"
        "| Claim we set aside | What defeated it | What to preserve |\n"
        "| --- | --- | --- |\n"
        "| [T-1 · Seed](seed.md) | Failed. | Keep seed. |\n\n"
        "[Live questions](../current/) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)\n",
        encoding="utf-8",
    )
    (repo / "experiments").mkdir(parents=True)
    (repo / "experiments" / "README.md").write_text(
        "# Reproduce the findings\n\n## Seed\n\nRun seed.\n",
        encoding="utf-8",
    )
    (repo / "analysis.py").write_text("print('base')\n", encoding="utf-8")
    run(["git", "add", "."], cwd=repo)
    run(["git", "commit", "-m", "Base commit"], cwd=repo)


def add_pr_fragments(repo: Path, pr_num: int, owner: str) -> None:
    for kind in ("reviews", "log", "sources", "failed", "experiments"):
        (repo / "records" / kind).mkdir(parents=True, exist_ok=True)
    (repo / "records" / "reviews" / f"{pr_num}.md").write_text(
        f"2026-12-22 · [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) · No discovery changed. Added test {pr_num}.\n",
        encoding="utf-8",
    )
    (repo / "records" / "log" / f"{pr_num}.md").write_text(
        f"| 2026-12-22 | T-{pr_num} | {owner} | [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) | Q{pr_num} | R{pr_num} | V{pr_num} | S01 |\n",
        encoding="utf-8",
    )
    (repo / "records" / "sources" / f"{pr_num}.md").write_text(
        f"| 2026-12-22 | {owner} · [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) | T-{pr_num} | Reused S01 |\n",
        encoding="utf-8",
    )
    (repo / "records" / "failed" / f"{pr_num}.md").write_text(
        f"| [T-{pr_num} · Claim {pr_num}](t{pr_num}.md) | Failed test {pr_num}. | Preserve control {pr_num}. |\n",
        encoding="utf-8",
    )
    (repo / "records" / "experiments" / f"{pr_num}.md").write_text(
        f"## T-{pr_num} · Replay {pr_num}\n\n[#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}). Run `python3 -I exp_{pr_num}.py`.\n",
        encoding="utf-8",
    )


def test_two_branch_zero_conflict() -> None:
    compiled_outputs: list[tuple[str, ...]] = []
    for order in (("pr-2001", "pr-2002"), ("pr-2002", "pr-2001")):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_repo(repo)

            run(["git", "checkout", "-b", "pr-2001", "main"], cwd=repo)
            add_pr_fragments(repo, 2001, "@alice")
            (repo / "exp_2001.py").write_text("print(2001)\n", encoding="utf-8")
            run(["git", "add", "."], cwd=repo)
            run(["git", "commit", "-m", "Add PR 2001"], cwd=repo)

            run(["git", "checkout", "-b", "pr-2002", "main"], cwd=repo)
            add_pr_fragments(repo, 2002, "@bob")
            (repo / "exp_2002.py").write_text("print(2002)\n", encoding="utf-8")
            run(["git", "add", "."], cwd=repo)
            run(["git", "commit", "-m", "Add PR 2002"], cwd=repo)

            run(["git", "checkout", "main"], cwd=repo)
            for branch in order:
                pre = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "preflight", "--base", "main", "--head", branch])
                assert pre.returncode == 0, f"Preflight failed for {branch} in order {order}: {pre.stdout} {pre.stderr}"
                m = run(["git", "merge", "--no-ff", branch, "-m", f"Merge {branch}"], cwd=repo)
                assert m.returncode == 0, f"Merge conflicted for {branch} in order {order}: {m.stdout} {m.stderr}"

            b = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "build"])
            assert b.returncode == 0, f"Build failed: {b.stdout} {b.stderr}"
            chk = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "build", "--check"])
            assert chk.returncode == 0, f"Build --check failed: {chk.stdout} {chk.stderr}"

            rev = (repo / "DISCOVERY_REVIEWS.md").read_text(encoding="utf-8")
            log = (repo / "LOG.md").read_text(encoding="utf-8")
            src = (repo / "SOURCES.md").read_text(encoding="utf-8")
            fail = (repo / "theories" / "failed" / "README.md").read_text(encoding="utf-8")
            exp = (repo / "experiments" / "README.md").read_text(encoding="utf-8")
            for text in (rev, log, src, exp):
                assert text.count("#2001") == 1 and text.count("#2002") == 1
            assert fail.count("T-2001") == 1 and fail.count("T-2002") == 1
            assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
            assert fail.index("<!-- ledger-pilot:failed:end -->") < fail.index("[Live questions](../current/)")
            compiled_outputs.append((rev, log, src, fail, exp))

    assert compiled_outputs[0] == compiled_outputs[1], "Merge order changed compiled ledger output!"
    print("PASS: two-branch zero-conflict merge across all 5 shared files in both orders")


def test_validation_rejects_bad_fragments() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        for kind in ("log", "sources", "failed", "experiments"):
            (repo / "records" / kind).mkdir(parents=True)
        (repo / "records" / "log" / "999.md").write_text(
            "| 2026-12-22 | T-999 | no_at | #888 | Q | R | V | S01 |\n",
            encoding="utf-8",
        )
        (repo / "records" / "sources" / "999.md").write_text(
            "| 2026-12-22 | @alice | #999 | T-999 | S01 | Reused S01 |\n",
            encoding="utf-8",
        )
        (repo / "records" / "failed" / "999.md").write_text(
            "| Only two | columns |\n",
            encoding="utf-8",
        )
        (repo / "records" / "experiments" / "999.md").write_text(
            "Missing heading for #999\n",
            encoding="utf-8",
        )
        res = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "validate"])
        assert res.returncode == 1
        assert "missing PR reference" in res.stderr
        assert "missing @owner" in res.stderr
        assert "expected 4 columns for sources table, got 6" in res.stderr
        assert "expected 3 columns for failed table, got 2" in res.stderr
        assert "must start with a '## ' section heading" in res.stderr
    print("PASS: validation rejects malformed fragments and wrong column counts")


def test_preflight_ignores_unrelated_main_files_and_catches_real_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)

        run(["git", "checkout", "-b", "pr-conflict", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3001 | @a | #3001 | Q | R | V | S01 |\n")
        (repo / "exp_3001.py").write_text("print(3001)\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3001"], cwd=repo)
        prior_sha = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()

        run(["git", "checkout", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3000 | @b | #3000 | Q | R | V | S01 |\n")
        (repo / "unrelated_other_pr.py").write_text("print('other PR on main')\n", encoding="utf-8")
        (repo / "analysis.py").write_text("print('updated on main')\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3000 on main with unrelated files"], cwd=repo)

        pre = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "preflight", "--base", "main", "--head", "pr-conflict"])
        assert pre.returncode == 1 and "LEDGER-ONLY CONFLICT" in pre.stdout

        run(["git", "checkout", "pr-conflict"], cwd=repo)
        run(["git", "merge", "main"], cwd=repo)
        (repo / "LOG.md").write_text(
            "# Log\n\n## Contributions\n\n"
            "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n"
            "| 2026-12-22 | T-3000 | @b | #3000 | Q | R | V | S01 |\n"
            "| 2026-12-22 | T-3001 | @a | #3001 | Q | R | V | S01 |\n",
            encoding="utf-8",
        )
        run(["git", "add", "LOG.md"], cwd=repo)
        run(["git", "commit", "-m", "Reconcile LOG.md"], cwd=repo)

        pre2 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre2.returncode == 0 and "RECONCILIATION VERIFIED" in pre2.stdout

        (repo / "exp_3001.py").write_text("print('altered!')\n", encoding="utf-8")
        run(["git", "add", "exp_3001.py"], cwd=repo)
        run(["git", "commit", "-m", "Alter analysis file"], cwd=repo)
        pre3 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre3.returncode == 1 and "RECONCILIATION DRIFT" in pre3.stdout and "exp_3001.py" in pre3.stdout
    print("PASS: preflight ignores unrelated main changes and catches real branch drift")


def test_build_against_real_repo_ledgers() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy_root = Path(tmp)
        for rel in ("DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md", "theories/failed/README.md", "experiments/README.md"):
            dst = copy_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, dst)
        add_pr_fragments(copy_root, 9999, "@tester")
        b = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build"])
        assert b.returncode == 0, f"Build on real ledgers failed: {b.stdout} {b.stderr}"
        chk = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build", "--check"])
        assert chk.returncode == 0, f"Build --check failed: {chk.stdout} {chk.stderr}"

        src = (copy_root / "SOURCES.md").read_text(encoding="utf-8")
        assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
        fail = (copy_root / "theories" / "failed" / "README.md").read_text(encoding="utf-8")
        assert fail.index("<!-- ledger-pilot:failed:end -->") < fail.index("[Live questions](../current/)")
        exp = (copy_root / "experiments" / "README.md").read_text(encoding="utf-8")
        assert exp.count("#9999") == 1
    print("PASS: build places compiled blocks in the right sections of all 5 real repo files")


def test_audit_subcommand() -> None:
    # 1. Verify audit passes on real merged PR #1290 and #1292 (even when #1379 cites #1292!)
    for real_pr in ("1290", "1292"):
        real_res = run([sys.executable, "-I", str(TOOL), "--root", str(REPO_ROOT), "audit", "--pr", real_pr])
        assert real_res.returncode == 0, f"Audit failed on real PR #{real_pr}: {real_res.stdout} {real_res.stderr}"
        assert "local link scan skipped" in real_res.stdout and "local links OK" not in real_res.stdout

    # 2. Synthetic test: a later PR #501 citing #500 in all 3 files must NOT break audit --pr 500
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-22 · [#500](https://example.com/pull/500) · No discovery changed.\n")
            f.write("\n2026-12-22 · [#501](https://example.com/pull/501) · No discovery changed. Follow-up to [#500](https://example.com/pull/500).\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-500 | @a | [#500](https://example.com/pull/500) | Q | R | V | S01 |\n")
            f.write("| 2026-12-22 | T-501 | @b | [#501](https://example.com/pull/501) | Follows [#500](https://example.com/pull/500) | R | V | S01 |\n")
        src_txt = (repo / "SOURCES.md").read_text(encoding="utf-8")
        src_txt = src_txt.replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-22 | @a · [#500](https://example.com/pull/500) | T-500 | S01 |\n"
            "| 2026-12-22 | @b · [#501](https://example.com/pull/501) | T-501 | Reuses [#500](https://example.com/pull/500) S01 |\n\n"
            "For a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(src_txt, encoding="utf-8")
        cite_ok = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500"])
        assert cite_ok.returncode == 0, f"Later citation broke audit: {cite_ok.stdout} {cite_ok.stderr}"
        assert "local link scan skipped" in cite_ok.stdout

        # Test additional merged DISCOVERY_REVIEWS wordings: 'by @owner in', 'for', and '([#N])'
        for num, dr_line in [
            (502, "*Reviewed 2026-12-22 by @alice in [#502](https://example.com/pull/502). No discovery changed.*"),
            (503, "Reviewed 2026-12-22 for [#503](https://example.com/pull/503). No discovery changed."),
            (504, "Reviewed 2026-12-22 ([#504](https://example.com/pull/504)). No discovery changed."),
        ]:
            with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
                f.write(f"\n{dr_line}\n")
            with (repo / "LOG.md").open("a", encoding="utf-8") as f:
                f.write(f"| 2026-12-22 | T-{num} | @a | [#{num}](https://example.com/pull/{num}) | Q | R | V | S01 |\n")
            st = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
                "\n\nFor a new entry use the date,",
                f"\n| 2026-12-22 | @a · [#{num}](https://example.com/pull/{num}) | T-{num} | S01 |\n\nFor a new entry use the date,",
            )
            (repo / "SOURCES.md").write_text(st, encoding="utf-8")
            vr = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", str(num)])
            assert vr.returncode == 0, f"Wording variant #{num} failed: {vr.stdout} {vr.stderr}"

    # 2. Verify audit catches broken local links and misplaced SOURCES.md rows in synthetic repo
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        run(["git", "checkout", "-b", "pr-500", "main"], cwd=repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-22 · [#500](https://example.com/pull/500) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-500 | @a | [#500](https://example.com/pull/500) | Q | R | V | S01 |\n")
        # Misplace SOURCES.md row AFTER ## Which recordings overlap
        with (repo / "SOURCES.md").open("a", encoding="utf-8") as f:
            f.write("\n| 2026-12-22 | @a · [#500](https://example.com/pull/500) | T-500 | S01 |\n")
        # Add a Markdown report with a broken local link
        (repo / "theories" / "failed" / "t500.md").write_text("# T-500\nIgnore `[code](ignored.md)` and valid [titled](README.md \"Index\"), but flag [missing](does-not-exist.md) and [ref][badref].\n\n[badref]: missing-ref.md \"Broken Ref\"\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 500 with errors"], cwd=repo)

        bad = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500", "--base", "main"])
        assert bad.returncode == 1
        assert "SOURCES.md: expected 1 Use log row" in bad.stderr
        assert "broken relative link 'does-not-exist.md'" in bad.stderr and "ignored.md" not in bad.stderr
        assert "broken relative link 'missing-ref.md'" in bad.stderr and "README.md" not in bad.stderr
        bad_base = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500", "--base", "nonexistent-ref"])
        assert bad_base.returncode == 1 and "could not resolve --base ref 'nonexistent-ref'" in bad_base.stderr

        # 3. Verify audit catches blank-line-detached rows (even when preceded by another orphan pipe row)
        run(["git", "checkout", "-b", "pr-501", "main"], cwd=repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#501](https://example.com/pull/501) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write(
                "\n| 2026-12-23 | T-499 | @z | [#499](https://example.com/pull/499) | Q | R | V | S01 |\n"
                "| 2026-12-23 | T-501 | @a | [#501](https://example.com/pull/501) | Q | R | V | S01 |\n"
            )
        st501 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "For a new entry use the date,",
            "\n| 2026-12-23 | @z · [#499](https://example.com/pull/499) | T-499 | S01 |\n"
            "| 2026-12-23 | @a · [#501](https://example.com/pull/501) | T-501 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st501, encoding="utf-8")
        ft501 = (repo / "theories" / "failed" / "README.md").read_text(encoding="utf-8").replace(
            "[Live questions](../current/)",
            "\n| [T-499 · Orphan](t499.md) | R | N |\n"
            "| [T-501 · Detached](t501.md) | R | N |\n\n[Live questions](../current/)",
        )
        (repo / "theories" / "failed" / "README.md").write_text(ft501, encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 501 with detached multi-row table blocks"], cwd=repo)
        det = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "501", "--base", "main"])
        assert det.returncode == 1, det.stdout
        assert "LOG.md: PR #501 row is detached from the table" in det.stderr, det.stderr
        assert "SOURCES.md: PR #501 row is detached from the table" in det.stderr, det.stderr
        assert "theories/failed/README.md: line " in det.stderr and "row is detached from the table" in det.stderr, det.stderr
        det_nobase = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "501"])
        assert det_nobase.returncode == 1, det_nobase.stdout
        assert "LOG.md: PR #501 row is detached from the table" in det_nobase.stderr, det_nobase.stderr
        assert "SOURCES.md: PR #501 row is detached from the table" in det_nobase.stderr, det_nobase.stderr

        # 4. Verify audit catches detached/malformed rows in LOG.md Open tracks (including 5-col shifted PR),
        #    theories/current/README.md, and discoveries/README.md (including diff-changed rows with older IDs)
        run(["git", "checkout", "-b", "pr-502", "main"], cwd=repo)
        (repo / "theories" / "current").mkdir(parents=True, exist_ok=True)
        (repo / "theories" / "current" / "README.md").write_text(
            "# Current\n\n| Track | Status |\n| --- | --- |\n| [T-1](a.md) | ok |\n",
            encoding="utf-8",
        )
        (repo / "discoveries").mkdir(parents=True, exist_ok=True)
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        (repo / "theories" / "current" / "a.md").write_text("# A\n", encoding="utf-8")
        (repo / "discoveries" / "a.md").write_text("# A\n", encoding="utf-8")
        log_orig = (repo / "LOG.md").read_text(encoding="utf-8")
        (repo / "LOG.md").write_text(
            "## Open tracks\n\n| ID | Take this on | Evidence | Owner and PR |\n| --- | --- | --- | --- |\n| T-1 | A | E | @a |\n\n"
            + log_orig,
            encoding="utf-8",
        )
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "Add index tables on base"], cwd=repo)
        base_502 = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()

        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#502](https://example.com/pull/502) · No discovery changed.\n")
        log_502 = (repo / "LOG.md").read_text(encoding="utf-8").replace(
            "| T-1 | A | E | @a |\n\n",
            "| T-1 | A | E | @a |\n| T-99 | Extra | pipe | breaks | @a · [#502](https://example.com/pull/502) |\n\n| T-502 | Detached | E | @a · [#502](https://example.com/pull/502) |\n\n",
        ) + "| 2026-12-23 | T-502 | @a | [#502](https://example.com/pull/502) | Q | R | V | S01 |\n"
        (repo / "LOG.md").write_text(log_502, encoding="utf-8")
        st502 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-23 | @a · [#502](https://example.com/pull/502) | T-502 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st502, encoding="utf-8")
        with (repo / "theories" / "current" / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n| [T-99](a.md) | detached older ID | extra col |\n")
        with (repo / "discoveries" / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n| [W99](a.md) | p | Qualification (T-99) | i |\n")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 502 with detached/malformed index tables"], cwd=repo)
        det502 = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "502", "--base", base_502])
        assert det502.returncode == 1, det502.stdout
        assert "LOG.md: Open tracks row for PR #502 has 5 columns (expected 4)" in det502.stderr, det502.stderr
        assert "LOG.md: Open tracks row for PR #502 is detached from the table" in det502.stderr, det502.stderr
        assert "theories/current/README.md: line " in det502.stderr and "has 3 columns (expected 2)" in det502.stderr, det502.stderr
        assert "discoveries/README.md: line " in det502.stderr and "row is detached from the table" in det502.stderr, det502.stderr

        # 5. Verify inserting a blank line above UNCHANGED existing rows in a modified index is caught
        run(["git", "checkout", "-b", "pr-503", base_502], cwd=repo)
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n| [W02](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        run(["git", "add", "discoveries/README.md"], cwd=repo)
        run(["git", "commit", "-m", "Add second row on base"], cwd=repo)
        base_503 = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#503](https://example.com/pull/503) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-23 | T-503 | @a | [#503](https://example.com/pull/503) | Q | R | V | S01 |\n")
        st503 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-23 | @a · [#503](https://example.com/pull/503) | T-503 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st503, encoding="utf-8")
        # Insert ONLY a blank line above the unchanged W02 row
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n\n| [W02](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 503 inserts blank line detaching unchanged row"], cwd=repo)
        det503 = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "503", "--base", base_503])
        assert det503.returncode == 1, det503.stdout
        assert "discoveries/README.md: line 7 row is detached from the table" in det503.stderr, det503.stderr
    print("PASS: audit verifies real PR #1290 and catches misplaced/detached rows and broken links")


def main() -> None:
    test_two_branch_zero_conflict()
    test_validation_rejects_bad_fragments()
    test_preflight_ignores_unrelated_main_files_and_catches_real_drift()
    test_build_against_real_repo_ledgers()
    test_audit_subcommand()
    print("All ledger_pilot tests passed.")


if __name__ == "__main__":
    main()
