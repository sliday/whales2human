"""Fail closed on unknown or overlapping split declarations. Python 3.11+."""

import argparse
import csv
import re
from datetime import date
from pathlib import Path

DEFAULT = Path(__file__).with_name("encounters.csv")


def index(rows):
    views = {}
    groups = set()
    for row in rows:
        day = date.fromisoformat(row["date"])
        group = row["encounter"]
        state = row["state"]
        owner = row["owner"]
        tokens = row["views"].split()
        if not group.strip() or group in groups or not tokens:
            raise ValueError(f"Missing views or repeated group {group}")
        groups.add(group)
        if state not in {"development", "reserved", "spent"}:
            raise ValueError(f"Unknown state {state}")
        if (state == "reserved") != bool(owner.strip()):
            raise ValueError(f"Only reservations need an owner ({group})")
        if not row["uses"].strip():
            raise ValueError(f"Missing plan or prior uses for {group}")
        for token in tokens:
            if token in views or not re.fullmatch(
                r"[A-Za-z0-9_-]+:[A-Za-z0-9_.-]+", token
            ):
                raise ValueError(f"Invalid or duplicate view {token}")
            views[token] = (day, group, state, owner)
    if not views:
        raise ValueError("Empty inventory")
    return views


def check(views, train, test, owner, confirm):
    if confirm and not test:
        raise ValueError("Confirmation needs a test group")
    partitions = {}
    used = set()
    for partition, items in (("train", train), ("test", test)):
        for token in items:
            if token not in views or token in used:
                raise ValueError(f"Unknown or repeated view {token}")
            used.add(token)
            day, group, state, holder = views[token]
            for key in (day, group):
                if partitions.setdefault(key, partition) != partition:
                    raise ValueError(f"Split crosses {key} at {token}")
            if partition == "train" and state != "development":
                raise ValueError(f"Training forbidden for {token} ({state})")
            if state == "reserved" and (holder != owner or not confirm):
                raise ValueError(f"Check reservation and owner for {token}")
            if confirm and partition == "test" and state != "reserved":
                raise ValueError(f"Previously viewed group {group}")


def check_sensor_keys():
    manifest = DEFAULT.parents[1] / "experiments" / "inputs.sha256"
    files = re.findall(r"^\w+\s+S06/(\S+)", manifest.read_text(), re.MULTILINE)
    expected = set()
    for name in files:
        tag = re.fullmatch(r"sw\d{2}_(\d{3}[a-z])prh\d+\.mat", name)
        if not tag:
            raise AssertionError(f"Unrecognized sensor file: {name}")
        expected.add("S06:" + tag[1])
    with DEFAULT.open(newline="") as stream:
        views = index(csv.DictReader(stream, strict=True))
    actual = {key for key in views if key.startswith("S06:")}
    if actual != expected:
        raise AssertionError(f"S06 inventory mismatch: {sorted(actual ^ expected)}")
    for tag in ("091a", "091b", "133a", "133b"):
        if views["S06:" + tag][1:3] != ("dm" + tag[:3], "spent"):
            raise AssertionError(f"Check T-244 group and state for {tag}")


def self_test():
    check_sensor_keys()
    sample = {
        "date": "2000-01-01",
        "encounter": "one",
        "state": "development",
        "owner": "",
        "views": "A:1 B:1",
        "uses": "known",
    }
    second = dict(sample, encounter="two", views="A:2")
    reserve = dict(
        sample,
        date="2000-01-02",
        encounter="new",
        state="reserved",
        owner="@test",
        views="C:1",
    )
    spent = dict(sample, date="2000-01-03", encounter="old", state="spent", views="D:1")
    v = index([sample, second, reserve, spent])
    check(v, ["A:1"], ["C:1"], "@test", True)
    check(v, ["A:1"], ["D:1"], "", False)
    for check_bad in [
        lambda: index([sample, sample]),
        lambda: index([sample, dict(second, views="A:1")]),
        lambda: check(v, ["A:1"], ["B:1"], "", False),
        lambda: check(v, ["A:1"], ["A:2"], "", False),
        lambda: check(v, [], ["C:1"], "@other", True),
        lambda: check(v, [], ["D:1"], "", True),
        lambda: check(v, ["D:1"], [], "", False),
        lambda: check(v, [], ["unknown"], "", False),
    ]:
        try:
            check_bad()
        except ValueError:
            continue
        raise AssertionError("Invalid split accepted")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, default=DEFAULT)
    p.add_argument("--train", nargs="+", default=[])
    p.add_argument("--test", nargs="+", default=[])
    p.add_argument("--owner")
    p.add_argument("--confirm", action="store_true")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
    try:
        with args.inventory.open(newline="") as stream:
            views = index(csv.DictReader(stream, strict=True))
        check(views, args.train, args.test, args.owner, args.confirm)
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        p.error(str(exc))
    print(len(views), "views,", len({r[1] for r in views.values()}), "groups.")
    for key in args.train + args.test:
        print(key, *views[key])
    print(
        "Inventory check only. Verify overlapping recordings and active PRs before scoring."
    )
