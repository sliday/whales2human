import unittest

import verify as t


class Tests(unittest.TestCase):
    """Check the frozen contract."""

    def test_maxima(self):
        self.assertEqual(
            t.enumerate_paths(2, 3, {(0, 0), (0, 1), (1, 1), (1, 2)}),
            [((0, 0), (1, 1)), ((0, 0), (1, 2)), ((0, 1), (1, 2))],
        )
        self.assertEqual(t.enumerate_paths(1, 2, set()), [()])

    def test_direct_products(self):
        rows = [
            (x + r * 100000, r, 2 * r + i, (s, s))
            for r in [1, 2]
            for i, (x, s) in enumerate(
                [(0, 110000), (2000000, 100000), (4000000, 110000)]
            )
        ]
        z = t.direct(rows)
        self.assertEqual(z[0:3], (2, 2, False))
        self.assertEqual(t.direct(rows[:3]), (0, 0, False))

    def test_pivot(self):
        d = {
            (False, False): (1, False),
            (False, True): (-1, True),
            (True, False): (1, False),
            (True, True): (-1, True),
        }
        self.assertEqual(t.pivots(d), [(0, 0, 0), (2, 0, 2)])

    def test_fraction_reader(self):
        x = t.rawrows(
            "Whale,REC,TsTo,nClicks,ICI1,ICI2\n1,sw091bx,0.0000005,2,0.2000005,0.1\n"
        )
        self.assertEqual(x, {"sw091bx": [(0, 1, 2, (200000,))]})

    def test_every_three_by_three_graph(self):
        from itertools import combinations, product

        edges = list(product(range(3), repeat=2))
        for mask in range(1 << len(edges)):
            links = {
                e: 1 + abs(e[0] - e[1]) for j, e in enumerate(edges) if mask & (1 << j)
            }
            data = {
                e: t.t.Step((e[0] + e[1]) % 3 - 1, t.F(1, 4), True)
                for e in links
                if t.t.pred(e) in links
            }
            x = t.t.solve(links, data)
            for size in range(3, -1, -1):
                paths = [
                    tuple(zip(a, b, strict=True))
                    for a in combinations(range(3), size)
                    for b in combinations(range(3), size)
                    if all(e in links for e in zip(a, b, strict=True))
                ]
                if paths:
                    break
            self.assertEqual(t.enumerate_paths(3, 3, links), sorted(paths))
            self.assertEqual(x.count, len(paths))
            self.assertEqual(
                x.path, min(paths, key=lambda p: (sum(links[e] for e in p), p))
            )
            present = [{e for e in data if e in p and t.t.pred(e) in p} for p in paths]
            self.assertEqual(x.use, {e: sum(e in s for s in present) for e in data})
            scores = [sum(data[e].gain for e in s) for s in present]
            self.assertEqual((x.low, x.high), (min(scores), max(scores)))
