"""Where the rule was chosen: 29 tags of 2016, 2017 and 2019, marks from S300F, depths from S148M and S160W.

python3 -I development.py HERE FOLDER_WITH_SVG Manuscript_mtab_etab.Rd 2019.Rdata"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from plots import read
from rule import count, expected, marked, moments, report, score, verdict
from tables import s148m, s160w, shift

OLD = dict(zip("sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a".split(),
               (2, 12, 22, 28, 34, 46, 58, 70, 80, 92, 108, 120, 130, 146, 158, 172)))
NEW = dict(zip("sw19_241a sw19_241b sw19_243a sw19_244a sw19_245a sw19_248b sw19_250b sw19_253b sw19_253c sw19_254a sw19_255b sw19_255c sw19_259b".split(),
               (182, 195, 208, 218, 230, 240, 256, 268, 275, 285, 298, 311, 331)))


def tag(page, T):
    """The table of a tag with the slow clicks of its page. The page runs on UTC hours of the day."""
    x = np.concatenate(page["trace"])
    x = x[np.argsort(x[:, 0], kind="stable")]
    day = (T["utc"] + T["t"][0]) % 86400 - T["t"][0]
    off, d = min(shift(T, x[:, 0], x[:, 1], day + k * 86400, 90) for k in (-1, 0, 1))
    return off, dict(T, slow=np.sort(page["marks"]["slow"][:, 0]) - d)


def grid(T, rng, column=64.3, row=3.6):
    """Put the slow clicks on the grid of the thesis figure, one unit of error in depth, and read them back by the rule for that figure."""
    from thesis import settle
    s = T["slow"][(T["slow"] >= T["t"][0]) & (T["slow"] <= T["t"][-1])]
    first = rng.random() * column
    x = np.floor((s + first) / column) * column - first + column / 2
    y = np.round(np.interp(s, T["t"], T["z"]) / row) * row + rng.normal(0, row, len(s))
    return dict(T, slow=settle(T, x, y, column))


if __name__ == "__main__":
    A, B, tables = s148m(sys.argv[3]), s160w(sys.argv[4]), {}
    print("middle difference between the page and the table, m:")
    for w, n in (OLD | NEW).items():
        off, T = tag(read(f"{sys.argv[2]}/{n}.svg"), (A if w in A else B)[w])
        print(f"  {w} {off:.1f}", end="" if off <= 10 else " left out")
        if off <= 10:
            tables[w] = T
    print("\n")
    old, new = [w for w in tables if w in OLD], [w for w in tables if w in NEW]
    report(tables, {"2016 and 2017": old, "2019": new})
    S = {w: [(M, expected(M), marked(T, M)) for M in (moments(T), moments(T, "down"))] for w, T in tables.items()}
    rng, has = np.random.default_rng(1), [w for w in S if S[w][0][2].any() and count(*S[w][0])[0]]
    print(f"\nsix whales drawn from the {len(has)} with a case, 500 times, marks on the grid of the thesis figure:")
    for name, part in ("the whole effect", 1), ("70% of it", .7), ("half of it", .5), ("no effect", 0):
        won = []
        for i in range(500):
            both = {}, {}
            for w in rng.choice(has, 6, replace=False):
                on, turn, luck = marked(grid(tables[w], rng), S[w][0][0]), rng.integers(1 << 30), rng.random(len(S[w][0][0])) > part
                for out, (M, base, _) in zip(both, S[w]):
                    M, mine = M.copy(), np.roll(on, turn % max(len(on), 1)) if part == 0 else on
                    if 0 < part < 1:
                        lost = luck & mine & ~np.isnan(base)
                        M[lost, 4] = rng.random(lost.sum()) < base[lost]
                    out[w] = M, base, mine
            won.append(verdict(*(score(x, 2000, i) for x in both)))
        print(f"  {name}: held in {np.mean([v == 'HELD' for v in won]):.0%}, no decision in {np.mean([v == 'NO DECISION' for v in won]):.0%}")
