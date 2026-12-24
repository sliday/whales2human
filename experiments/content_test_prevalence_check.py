"""Independent arithmetic and decision check for aggregate T-1533 outputs."""
import csv
import sys


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_baseline(path):
    data = {r["setting"]: r for r in rows(path)}
    assert set(data) == {"speaking", "strangers"}
    for name, r in data.items():
        draws, hits = int(r["draws"]), int(r["hits"])
        assert draws == 200
        assert abs(float(r["rate"]) - hits / draws) < 5e-7
        assert int(r["min_pairs"]) == int(r["max_pairs"]) == 897
        print(f"baseline {name}: {hits}/{draws} = {hits / draws:.3%}")
    passes = int(data["speaking"]["hits"]) / 200 >= 0.80 and int(data["strangers"]["hits"]) / 200 <= 0.10
    print("baseline stop gate:", "PASS" if passes else "FAIL")
    return passes


def check_prevalence(path, setting="speaking"):
    data = rows(path)
    assert len(data) == 1
    r = data[0]
    assert r["setting"] == f"prevalence_only_{setting}"
    samples, per, total, hits = (int(r[k]) for k in ("samples", "permutations_per_sample", "pseudo_samples", "hits"))
    assert samples == 200 and per == 99 and total == samples * per == 19800
    assert 0 <= hits <= total
    rate = hits / total
    assert abs(float(r["rate"]) - rate) < 5e-7
    assert int(r["min_pairs"]) == int(r["max_pairs"]) == 897
    assert int(r["seed"]) == 20261223
    print(f"prevalence-only {setting}: {hits}/{total} = {rate:.3%}")
    if setting == "speaking":
        print("prevalence alone passes original 80% speaking criterion:", "YES" if rate >= 0.80 else "NO")
    else:
        print("prevalence-only strangers exceed the 10% diagnostic threshold:", "YES" if rate > 0.10 else "NO")
    return rate


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: content_test_prevalence_check.py baseline.csv prevalence.csv [prevalence-strangers.csv]")
    if not check_baseline(sys.argv[1]):
        raise SystemExit("baseline gate failed; prevalence verdict invalid")
    check_prevalence(sys.argv[2])
    if len(sys.argv) == 4:
        check_prevalence(sys.argv[3], "strangers")
