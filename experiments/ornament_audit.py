"""Exploratory check of the pairing proxy only. No ornament labels or outcomes."""
import argparse
import csv
import hashlib
from pathlib import Path

EXPECTED_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = "106ab 114ab 119ab 061b 078abc 085a 090ab".split()
DEV = {"sw" + d[:3] + x: d[:3] for d in DATES for x in d[3:]}


def pair_literal(obs):
    """Literal notebook replay pass: greedy < 2 s without checking delta >= 0."""
    blocks = []
    prev = None
    for a in obs:
        if not blocks or a[0] != prev[0] + 1 or a[1] != prev[1] or a[2] - prev[2] >= 12:
            blocks.append([])
        blocks[-1].append(a)
        prev = a
    pairs = []
    for group in blocks:
        j = 0
        while j < len(group):
            if j + 1 < len(group) and group[j + 1][2] - group[j][2] < 2:
                pairs.append((group[j], group[j + 1]))
                j += 2
            else:
                j += 1
    # A second traversal needs neither blocks nor a look-ahead.
    check = []
    pending = None
    for b in obs:
        if pending and pending[0] + 1 == b[0] and pending[1] == b[1] and b[2] - pending[2] < 2:
            check.append((pending, b))
            pending = None
        else:
            pending = b
    assert pairs == check
    return pairs, blocks


def pair_chronology_valid(obs):
    """Chronology-valid sensitivity pass: require 0 <= delta < 2 and split blocks on delta < 0."""
    blocks = []
    prev = None
    backward_transitions = []
    for a in obs:
        if not blocks or a[0] != prev[0] + 1 or a[1] != prev[1]:
            blocks.append([])
        else:
            delta = a[2] - prev[2]
            if delta < 0:
                backward_transitions.append((prev, a))
                blocks.append([])
            elif delta >= 12:
                blocks.append([])
        blocks[-1].append(a)
        prev = a
    pairs = []
    for group in blocks:
        j = 0
        while j < len(group):
            if j + 1 < len(group) and 0 <= group[j + 1][2] - group[j][2] < 2:
                pairs.append((group[j], group[j + 1]))
                j += 2
            else:
                j += 1
    check = []
    pending = None
    for b in obs:
        if (
            pending
            and pending[0] + 1 == b[0]
            and pending[1] == b[1]
            and 0 <= b[2] - pending[2] < 2
        ):
            check.append((pending, b))
            pending = None
        else:
            pending = b
    assert pairs == check
    return pairs, backward_transitions, blocks


def run_self_test():
    """Verify backward jumps (-0.5 s and -20.0 s) are rejected and split blocks cleanly."""
    synthetic = [
        (1, "sw999a", 10.0, 1),
        (2, "sw999a", 9.5, 1),   # -0.5 s backward jump -> must split block, not pair (1, 2)
        (3, "sw999a", 10.5, 1),  # +1.0 s forward -> pairs (2, 3) (same-role, both-1)
        (4, "sw999a", 30.0, 2),  # +19.5 s -> new block
        (5, "sw999a", 10.0, 2),  # -20.0 s backward jump -> must split block, not pair (4, 5)
        (6, "sw999a", 11.0, 3),  # +1.0 s forward -> pairs (5, 6) (different roles)
    ]
    lit_pairs, lit_blocks = pair_literal(synthetic)
    assert [(a[0], b[0]) for a, b in lit_pairs] == [(1, 2), (4, 5)], lit_pairs
    assert len(lit_blocks) == 2, lit_blocks

    cv_pairs, back_jumps, cv_blocks = pair_chronology_valid(synthetic)
    assert [(a[0], b[0]) for a, b in cv_pairs] == [(2, 3), (5, 6)], cv_pairs
    assert [(a[0], b[0]) for a, b in back_jumps] == [(1, 2), (4, 5)], back_jumps
    assert [[x[0] for x in blk] for blk in cv_blocks] == [[1], [2, 3], [4], [5, 6]], cv_blocks
    assert sum(a[3] == b[3] for a, b in cv_pairs) == 1
    assert sum(a[3] == b[3] == 1 for a, b in cv_pairs) == 1
    print(
        "Self-test passed: backward jumps (-0.5 s, -20.0 s) rejected and split blocks cleanly "
        f"(literal pairs={len(lit_pairs)}, chronology-valid pairs={len(cv_pairs)}, "
        f"skipped backward transitions={len(back_jumps)}, blocks={len(cv_blocks)})."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Audit S01 greedy <2 s pairing (literal notebook replay + chronology-valid sensitivity pass)."
    )
    parser.add_argument("csv_path", nargs="?", type=Path, help="Path to S01/sperm-whale-dialogues.csv")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run built-in synthetic self-test verifying -0.5 s and -20.0 s backward jumps split blocks.",
    )
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        if args.csv_path is None:
            return
    if args.csv_path is None:
        parser.error("csv_path is required unless --self-test is given.")

    src = args.csv_path
    assert hashlib.sha256(src.read_bytes()).hexdigest() == EXPECTED_SHA256
    with src.open(encoding="utf-8-sig", newline="") as f:
        rows = list(enumerate(csv.DictReader(f), 2))
    assert sum(r["REC"][:6] in DEV for _, r in rows) == 3030
    # The original block loop ends one coda before the full table ends.
    obs = [(i, r["REC"][:6], float(r["TsTo"]), int(r["Whale"])) for i, r in rows[:-1] if r["REC"][:6] in DEV]

    lit_pairs, _ = pair_literal(obs)
    print("Literal notebook replay (< 2 s, no nonnegativity check)")
    print("rows, pairs, same role, both 1, nonpositive onset difference")
    for key in [d[:3] for d in DATES] + ["all"]:
        ps = [(a, b) for a, b in lit_pairs if key in ("all", DEV[a[1]])]
        print(
            key,
            sum(key in ("all", DEV[a[1]]) for a in obs),
            len(ps),
            sum(a[3] == b[3] for a, b in ps),
            sum(a[3] == b[3] == 1 for a, b in ps),
            sum(b[2] <= a[2] for a, b in ps),
        )
    print("First increasing role 1 pair (CSV rows)", next((a[0], b[0]) for a, b in lit_pairs if a[3] == b[3] == 1 and a[2] < b[2]))

    cv_pairs, back_jumps, _ = pair_chronology_valid(obs)
    print()
    print("Chronology-valid sensitivity pass (0 <= delta < 2 s; delta < 0 splits block)")
    print("rows, pairs, same role, both 1, zero-delta pairs, skipped backward transitions")
    for key in [d[:3] for d in DATES] + ["all"]:
        ps = [(a, b) for a, b in cv_pairs if key in ("all", DEV[a[1]])]
        bj = [(a, b) for a, b in back_jumps if key in ("all", DEV[a[1]])]
        print(
            key,
            sum(key in ("all", DEV[a[1]]) for a in obs),
            len(ps),
            sum(a[3] == b[3] for a, b in ps),
            sum(a[3] == b[3] == 1 for a, b in ps),
            sum(b[2] == a[2] for a, b in ps),
            len(bj),
        )
    print(
        f"Chronology-valid totals: all_close_pairs={len(cv_pairs)}, "
        f"same_role_pairs={sum(a[3] == b[3] for a, b in cv_pairs)}, "
        f"both_role_1_pairs={sum(a[3] == b[3] == 1 for a, b in cv_pairs)}, "
        f"skipped_backward_transitions={len(back_jumps)}"
    )


if __name__ == "__main__":
    main()
