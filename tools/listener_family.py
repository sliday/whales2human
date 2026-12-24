"""Private aggregate rehearsal for a frozen family. See listener-family.md."""
import argparse
import hashlib
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path

ALPHA = F(1, 20)
UNSCORED = {"declined", "uncertain", "setup_failed", "no_score", "withheld"}


def tail(n, k, prob):
    """Exact P(Bin(n,prob) >= k), including impossible thresholds."""
    a, d = prob.numerator, prob.denominator
    return F(sum(comb(n, j) * a**j * (d-a)**(n-j)
                 for j in range(k, n+1)), d**n)


def critical(n, m):
    """Fewest wins that pass even at the first Holm step."""
    total = 0
    for j in range(n, -1, -1):
        total += comb(n, j)
        if total * 20 * m > 2**n:
            return j + 1
    raise ArithmeticError("invalid cutoff")


def first_design(m, win=F(7, 10)):
    for n in range(1, 501):
        k = critical(n, m)
        if tail(n, k, win) >= F(4, 5):
            return n, k
    raise ValueError("no qualifying design through 500 groups")


def scenario(n, m, coverage, win):
    """Unconditional detection and no-score probabilities, no Monte Carlo."""
    k = critical(n, m)
    good = missed = F(0)
    for seen in range(n+1):
        mass = comb(n, seen) * coverage**seen * (1-coverage)**(n-seen)
        if 5 * seen < 4 * n:
            missed += mass
        elif mass:
            good += mass * tail(seen, k, win)
    return good, missed


def holm(raw):
    adjusted = {}
    top = F(0)
    for rank, name in enumerate(sorted(raw, key=lambda x: (raw[x], x))):
        top = max(top, min(F(1), (len(raw)-rank)*raw[name]))
        adjusted[name] = top
    return adjusted


def require(ok, message):
    if not ok:
        raise ValueError(message)


def index(rows):
    require(type(rows) is list and rows, "expected a nonempty array")
    result = {}
    for row in rows:
        require(type(row) is dict, "row must be an object")
        name = row.get("id")
        require(isinstance(name, str) and name and name == name.strip()
                and name not in result, "invalid or repeated ID")
        result[name] = row
    return result


def decide(plan, results):
    """Return one line per planned ID, preserving missing and failed tests."""
    tests, scores = index(plan), index(results)
    require(tests.keys() == scores.keys(), "missing or extra result ID")
    raw, status, batches = {}, {}, set()
    for name, row in tests.items():
        require(set(row) == {"id", "n", "batch", "plan", "code"}, "plan keys")
        for key in ("batch", "plan", "code"):
            value = row[key]
            require(type(value) is str and value and value == value.strip(), key)
        require(row["batch"] not in batches, "same batch twice")
        batches.add(row["batch"])
        n = row["n"]
        require(type(n) is int and 1 <= n <= 2000, "invalid planned n")
        result = scores[name]
        require(result.get("batch") == row["batch"], "wrong batch for ID")
        state = result.get("status")
        require(type(state) is str, "status must be text")
        raw[name] = F(1)
        if state == "scored":
            require(set(result) == {"id", "batch", "status", "covered", "wins"}, "score keys")
            seen, wins = result["covered"], result["wins"]
            require(type(seen) is int and type(wins) is int and 0 <= wins <= seen <= n,
                    "invalid counts")
            if 5*seen < 4*n:
                state = "insufficient_coverage"
            else:
                raw[name] = tail(n, wins, F(1, 2))
        else:
            require(set(result) == {"id", "batch", "status", "reason"} and state in UNSCORED
                    and type(result["reason"]) is str and result["reason"].strip(),
                    "give the status and reason for each unscored row")
        status[name] = state
    adjusted = holm(raw)
    for name in tests:
        outcome = status[name]
        if outcome == "scored":
            outcome = "passes" if adjusted[name] <= ALPHA else "does_not_pass"
        yield dict(scores[name], n=tests[name]["n"], verdict=outcome,
                   raw=str(raw[name]), adjusted=str(adjusted[name]))


def unique(items):
    values = dict(items)
    require(len(values) == len(items), "duplicate JSON key")
    return values


def run(plan_bytes, expected, score_bytes):
    require(hashlib.sha256(plan_bytes).hexdigest() == expected, "changed plan")
    envelope = json.loads(score_bytes, object_pairs_hook=unique)
    require(type(envelope) is dict and set(envelope) == {"family_sha256", "rows"}
            and envelope["family_sha256"] == expected, "scores for another plan")
    return list(decide(json.loads(plan_bytes, object_pairs_hook=unique), envelope["rows"]))


def demo():
    for m in (1, 3, 100):
        n, k = first_design(m)
        print("tests, planned, wins", m, n, k)
        for size in (n, n+1):
            values = [scenario(size, m, F(1), F(x, 10))[0] for x in (5, 6, 7)]
            print(size, "cut", critical(size, m), "null / .60 / .70",
                  *(f"{float(v):.6f}" for v in values))
    for n in (55, 54):
        for c in (F(1), F(4, 5)):
            for p in (F(1, 2), F(3, 5), F(7, 10)):
                good, missed = scenario(n, 3, c, p)
                print(n, "coverage", float(c), "win", float(p),
                      f"pass {float(good):.6f} no score {float(missed):.6f}")
    plan = [dict(id=i, batch="mock-"+i, n=12, plan="P1", code="C1") for i in "ABC"]
    scores = [dict(id="A", batch="mock-A", status="scored", covered=12, wins=10),
              dict(id="B", batch="mock-B", status="scored", covered=12, wins=6),
              dict(id="C", batch="mock-C", status="no_score", reason="mock sensor failure")]
    for row in decide(plan, scores):
        print(json.dumps(row))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="action", required=True)
    modes.add_parser("demo")
    check = modes.add_parser("score")
    check.add_argument("plan", type=Path)
    check.add_argument("sha256")
    check.add_argument("results", type=Path)
    args = cli.parse_args()
    if args.action == "demo":
        demo()
    else:
        output = run(args.plan.read_bytes(), args.sha256, args.results.read_bytes())
        print(json.dumps(output, indent=2))
