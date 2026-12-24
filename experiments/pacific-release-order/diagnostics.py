"""Post hoc ID-order and location-label diagnostics for the linked Pacific releases."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import importlib.util
from pathlib import Path
import re


def rises(rows):
    previous = {}
    increasing = total = 0
    for (day, identifier), (place, group, _) in rows.items():
        block = day, place, group
        suffix = re.search(r'[0-9]+$', identifier)
        number = int(suffix[0]) if suffix else None
        if number is not None and previous.get(block) is not None:
            increasing += number > previous[block]
            total += 1
        previous[block] = number
    return increasing, total


def location_audit(a, b):
    place_counts = Counter()
    count_only = both = 0
    memberships = {}
    limit = Fraction('0.00101')
    for day, identifier in a.keys() & b.keys():
        key = day, identifier
        place_a, group_a, gaps_a = a[key]
        place_b, group_b, gaps_b = b[key]
        if len(gaps_a) != len(gaps_b):
            count_only += place_a == place_b
            both += place_a != place_b
            continue
        if place_a != place_b:
            place_counts[place_a, place_b] += 1
        if all(abs(x - y) <= limit for x, y in zip(gaps_a, gaps_b)):
            memberships[key] = day, group_a, group_b
    support = Counter(memberships.values())
    retained = {key: block for key, block in memberships.items() if support[block] >= 10}
    maps = []
    for rows in (a, b):
        groups = defaultdict(list)
        for key in rows:
            if key in retained:
                groups[retained[key]].append(key)
        maps.append({key: prior for order in groups.values() for prior, key in zip(order, order[1:])})
    orders_a, orders_b = maps
    changes = sum(prior != orders_b.get(key) for key, prior in orders_a.items())
    print('Place-only exclusions:', sorted(place_counts.items()))
    print(f'Count-only exclusions: {count_only}, both: {both}')
    print(f'Ignore location: anchors={len(orders_a)} dates={len({key[0] for key in orders_a})} order_changes={changes}')


def main(s02, s19):
    path = Path(__file__).with_name('check.py')
    spec = importlib.util.spec_from_file_location('independent_order_check', path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    a, _ = checker.source(s02, True)
    b, _ = checker.source(s19, False)
    for name, rows in (('S02', a), ('S19', b)):
        increasing, total = rises(rows)
        print(f'{name}: trailing integer rises on {increasing}/{total} eligible within-block steps')
    location_audit(a, b)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s02', type=Path)
    parser.add_argument('s19', type=Path)
    args = parser.parse_args()
    main(args.s02, args.s19)
