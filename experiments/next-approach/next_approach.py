"""Does a whale set off towards another one sooner just after a coda than a little later?

The rule was fixed before anyone here had seen the logs it asks for. Take out the days listed in plan.md under "Left out"
before you run it. Needs Python 3.11 or newer and numpy.

  python3 -I next_approach.py --self-test               check the counting against a plain second version
  python3 -I next_approach.py --example DIR             write a made-up log, to show the format
  python3 -I next_approach.py --log films.csv moves.csv codas.csv [blind.csv] [--counts counts.csv]
  python3 -I next_approach.py --together counts.csv ... put logs together from their counts, in order of arrival
  python3 -I next_approach.py --simulate [--runs 500]   what the rule says on made-up logs

films.csv  film,day,length_s          one row per film; the day may be any label
moves.csv  film,kind,start_s,stop_s   kind is approach or touch; stop_s may be empty
codas.csv  film,start_s               every coda heard, whoever made it
blind.csv  film,start_s,stop_s        sound that could not be judged, or whales out of view

Only counts per day and the verdict are printed, no times and no film names. counts.csv holds the seconds and starts of
each filming day and class, for both counts. Its days are numbered, so it gives no dates. Nothing else is needed to put
logs together.
"""

import argparse
import csv
import multiprocessing as mp
import pathlib
import tempfile

import numpy as np

WIN = 10  # a fresh coda is 1 to 10 s old, an older one 11 to 20 s
REST = 3  # an approach may be a new one 3 s after the last move
BACK = 3  # every start is placed 3 s earlier, as a log may note it late
EDGES = (15, 45)  # seconds since the last move: up to 15, up to 45, longer; "none yet" is a class of its own
BAR, SMALLEST = 1.3, 1.5  # "yes" needs the whole range above BAR, "no" needs it below SMALLEST
MIN_EXPECTED, MIN_DAYS = 15, 8  # starts expected by chance in the rarer kind of seconds, and days with starts


def earlier(moving, start):
    """Every start placed BACK seconds earlier, but not before the end of the move before it."""
    under_way, placed = moving.copy(), np.zeros_like(start)
    for f, s in zip(*np.nonzero(start), strict=True):
        a = s
        while a > max(s - BACK, 0) and not moving[f, a - 1]:
            a -= 1
        under_way[f, a:s] = placed[f, a] = True
    return under_way, placed


def count(length, moving, start, coda, blind):
    """Per film and class of time since the last move: seconds and starts after a fresh coda, then after an older one."""
    films, seconds = moving.shape
    t = np.arange(seconds)
    since = np.full((films, seconds), -1)  # seconds since the last move stopped, -1 before the first one
    last = np.full(films, -(10**6))
    for s in range(seconds):
        since[:, s] = np.where(last > -(10**6), s - last, -1)
        last = np.where(moving[:, s], s + 1, last)

    def within(x, a, b):
        """True where x holds in any of the seconds a to b earlier."""
        c = np.cumsum(np.pad(x, ((0, 0), (1, 0))), 1)
        return c[:, np.maximum(t - a + 1, 0)] > c[:, np.maximum(t - b, 0)]

    quiet = (~moving | start) & (t < length[:, None]) & (t >= 2 * WIN) & ((since == -1) | (since >= REST))
    quiet &= ~within(blind, 0, 2 * WIN)
    fresh, older = within(coda, 1, WIN), within(coda, WIN + 1, 2 * WIN)
    kind = np.where(since == -1, 0, 1 + np.searchsorted(EDGES, since, side="left"))
    table = np.zeros((films, len(EDGES) + 2, 4), int)
    for j, chosen in enumerate((fresh & ~older, fresh & ~older & start, older & ~fresh, older & ~fresh & start)):
        f, s = np.nonzero(quiet & chosen)
        np.add.at(table, (f, kind[f, s], j), 1)
    return table


def both(length, moving, start, coda, blind):
    """The counts with starts placed earlier, and with starts as noted."""
    return count(length, *earlier(moving, start), coda, blind), count(length, moving, start, coda, blind)


def summary(day, table, rng, boots):
    """Mantel-Haenszel ratio of the two rates over the classes, with days drawn again for the range."""
    days, at = np.unique(day, return_inverse=True)
    daily = np.zeros((days.size, *table.shape[1:]))
    np.add.at(daily, at, table)
    draws = rng.multinomial(days.size, np.full(days.size, 1 / days.size), boots)
    t1, a, t0, b = np.moveaxis(np.tensordot(np.vstack([np.ones(days.size), draws]), daily, 1), 2, 0)
    n = np.maximum(t1 + t0, 1)
    ratio = ((a * t0 / n).sum(1) + 0.25) / ((b * t1 / n).sum(1) + 0.25)
    lo, hi = np.percentile(ratio[1:], [2.5, 97.5])
    expected = min(((a + b) * t / n)[0].sum() for t in (t1, t0))
    with_starts = int((daily[:, :, [1, 3]].sum((1, 2)) > 0).sum())
    enough = expected >= MIN_EXPECTED and with_starts >= MIN_DAYS
    return {"ratio": ratio[0], "lo": lo, "hi": hi, "expected": expected, "days": with_starts, "enough": enough}


def judge(day, placed, noted, rng, boots):
    """A yes must hold with starts placed earlier. A no must hold both ways, as very fast responses need the noted start."""
    first, second = summary(day, placed, rng, boots), summary(day, noted, rng, boots)
    say = "cannot tell"
    if first["enough"] and first["lo"] > BAR:
        say = "yes"
    elif first["enough"] and second["enough"] and max(first["hi"], second["hi"]) < SMALLEST:
        say = "no"
    return say, first, second


def simulate(
    rng, films, days, mean_len, coda_rate, rate, effect=1.0, lasts=WIN, calls=1.0, moves=1.0, spell=30,
    touch=1.4, closing=1.0, late=0, broken=0.0, after=1.0, prompt=0.0,
):  # fmt: skip
    """A made-up log: approaches of 5 to 15 s that lead to a touch, as many touches without an approach, and codas.

    effect: true rise of the rate of new approaches for `lasts` seconds after a coda. calls, moves: rise of codas and of
    moves in the same lively spells of `spell` seconds, which fill 30% of the time. touch, closing: how much commoner
    codas are during a touch or an approach. late: an approach is noted up to this many seconds late. broken: share of
    approaches that end without a touch; a new one is then five times likelier for 10 s. after: rise of codas and moves
    alike for 15 s after a move. prompt: per second, something that draws a coda at once and, every other time, an
    approach 6 to 9 s later. Films also differ in how busy they are.
    """
    length = np.clip(rng.gamma(1.6, mean_len / 1.6, films), 25, 370).astype(int)
    seconds = length.max()
    day = rng.choice(days, films, p=rng.dirichlet(np.full(days, 1.5)))
    busy = np.exp(rng.normal(0, 0.6, films) - 0.18)
    lively = rng.random((films, seconds // spell + 2)) < 0.3
    phase = rng.integers(0, spell, films)
    coda, touching, nearing = (np.zeros((films, seconds), bool) for _ in range(3))
    left = np.where(rng.random(films) < 0.35, rng.exponential(8, films), 0).astype(int)  # of a touch, in seconds
    near, unseen, retry = (np.zeros(films, int) for _ in range(3))  # of an approach, of its unnoted part, of a retry
    heard, calm, due = np.full(films, -(10**6)), np.full(films, 10**6), np.full(films, -1)
    for s in range(seconds):
        now = lively[np.arange(films), (s + phase) // spell]
        mood = busy * np.where(calm < 15, after, 1.0)
        go = rate * mood * np.where(now, moves, 1.0) / (0.7 + 0.3 * moves)
        pull = np.where(s - heard <= lasts, effect, 1.0) * np.where(retry > 0, 5.0, 1.0)
        prompted = rng.random(films) < prompt
        due = np.where(prompted & (rng.random(films) < 0.5), rng.integers(6, 10, films), due - 1)
        idle = (left == 0) & (near == 0)
        begun = idle & ((rng.random(films) < go * pull) | (due == 0))
        straight = idle & ~begun & (rng.random(films) < go)
        over = near == 1
        off = over & (rng.random(films) < broken)
        near = np.where(begun, rng.integers(5, 16, films), np.maximum(near - 1, 0))
        unseen = np.where(begun, rng.integers(0, late + 1, films), np.maximum(unseen - 1, 0))
        retry = np.where(off, WIN, np.maximum(retry - 1, 0))
        left = np.where((over & ~off) | straight, 1 + rng.exponential(8, films).astype(int), np.maximum(left - 1, 0))
        calm = np.where((left > 0) | (near > 0), 0, calm + 1)
        touching[:, s], nearing[:, s] = left > 0, (near > 0) & (unseen == 0)
        talk = np.where(now, calls, 1.0) * np.where(left > 0, touch, np.where(near > 0, closing, 1.0))
        coda[:, s] = prompted | (rng.random(films) < coda_rate * mood * talk)
        heard = np.where(coda[:, s], s, heard)
    inside = np.arange(seconds) < length[:, None]
    return length, day, nearing & inside, touching & inside, coda & inside


def begins(run):
    return run & ~np.pad(run, ((0, 0), (1, 0)))[:, :-1]


HARD = {"closing": 4.0, "late": 4, "broken": 0.25}
CASES = [
    ("nothing links them", {}),
    ("lively half minutes, calls and moves x3", {"calls": 3.0, "moves": 3.0}),
    ("lively half minutes, calls and moves x5", {"calls": 5.0, "moves": 5.0}),
    ("lively half minutes, calls x10, moves x3", {"calls": 10.0, "moves": 3.0}),
    ("lively quarter minutes, calls x10, moves x3", {"calls": 10.0, "moves": 3.0, "spell": 15}),
    ("calls x4 during touch", {"touch": 4.0}),
    ("calls and moves x3 for 15 s after a move", {"after": 3.0}),
    ("calls x4 on approach, noted 0-4 s late", HARD),
    ("the same, and lively half minutes x3", HARD | {"calls": 3.0, "moves": 3.0}),
    ("calls x4 on approach, noted 0-10 s late", HARD | {"late": 10}),
    ("something prompts a coda, then an approach", {"prompt": 0.002}),
    ("a coda doubles new approaches", {"effect": 2.0}),
    ("doubles, lively, calls x10, moves x2", {"effect": 2.0, "calls": 10.0, "moves": 2.0}),
    ("doubles, calls x4 on approach, 0-4 s late", HARD | {"effect": 2.0}),
    ("a coda triples new approaches", {"effect": 3.0}),
    ("triples them, but only for 3 s", {"effect": 3.0, "lasts": 3}),
]
LOGS = [
    ("thesis log: 464 codas, 5 h 20 min, 72 days", {"films": 224, "days": 72, "mean_len": 86, "codas": 464}),
    ("2020 log, all film: 1,324 codas, 25 h 33 min, 114 days", {"films": 1070, "days": 114, "mean_len": 86, "codas": 1324}),
    ("2020 log, less film: 1,324 codas, about 8 h, 77 days", {"films": 324, "days": 77, "mean_len": 86, "codas": 1324}),
]  # fmt: skip
RATES = {5: 0.005, 10: 0.0105}  # per second, for an approach to begin in 5 or 10% of 10-second windows


def fitted(log, case, rate, scale):
    """The size of a made-up log, with the coda rate at which logs of this case hold as many codas as the real one."""
    size = {"films": log["films"] * scale, "days": log["days"] * scale, "mean_len": log["mean_len"]}
    coda_rate = log["codas"] / (log["films"] * log["mean_len"])
    for _ in range(3):
        made = [
            simulate(np.random.default_rng(i), **size, coda_rate=coda_rate, rate=rate, **case)[-1].sum()
            for i in range(4)
        ]
        coda_rate *= log["codas"] * scale / np.mean(made)
    return size | {"coda_rate": coda_rate}


def job(task):
    seed, size, case, rate = task
    rng = np.random.default_rng(seed)
    length, day, nearing, touching, coda = simulate(rng, rate=rate, **size, **case)
    tables = both(length, nearing | touching, begins(nearing), coda, np.zeros_like(coda))
    say, first, _ = judge(day, *tables, rng, 400)
    return say, first["ratio"], tables[0][:, :, [1, 3]].sum(), coda.sum()


def run_simulation(runs, scale, procs):
    with mp.get_context("fork").Pool(procs) as pool:
        for log_name, log in LOGS:
            for rate, per_second in RATES.items():
                times = f"{scale} times the " if scale > 1 else ""
                print(f"\n{times}{log_name}; approaches begin in {rate}% of 10-second windows")
                print(f"{'truth':46s} yes   no  cannot tell  ratio  starts compared  codas")
                for name, case in CASES:
                    size = fitted(log, case, per_second, scale)
                    tasks = [(7919 * i + 13, size, case, per_second) for i in range(runs)]
                    say, *numbers = zip(*pool.map(job, tasks, chunksize=4), strict=True)
                    yes, no, open_ = (say.count(k) / runs for k in ("yes", "no", "cannot tell"))
                    ratio, starts, codas = (np.median(x) for x in numbers)
                    print(
                        f"{name:46s}{yes:4.0%} {no:4.0%} {open_:12.0%} {ratio:6.2f} {starts:16.0f} {codas:6.0f}",
                        flush=True,
                    )


def plain(length, moving, start, coda, blind):
    """The same table for one film, second by second, sharing no code with count()."""
    table = [[0, 0, 0, 0] for _ in range(4)]
    last = None
    for s in range(length):
        gap = None if last is None else s - last
        busy = (moving[s] and not start[s]) or (gap is not None and gap < 3)
        if s >= 20 and not busy and not any(blind[s - 20 : s + 1]):
            fresh, older = any(coda[s - 10 : s]), any(coda[s - 20 : s - 10])
            if fresh != older:
                row = table[0 if gap is None else 1 if gap <= 15 else 2 if gap <= 45 else 3]
                row[0 if fresh else 2] += 1
                row[1 if fresh else 3] += int(start[s])
        if moving[s]:
            last = s + 1
    return table


def self_test():
    rng = np.random.default_rng(5)
    checked = 0
    for _ in range(20):
        length, day, nearing, touching, coda = simulate(rng, 30, 8, 90, 0.05, 0.02, effect=2.0, moves=2.0, **HARD)
        blind = (rng.random(coda.shape) < 0.01) & (np.arange(coda.shape[1]) < length[:, None])
        moving, start = earlier(nearing | touching, begins(nearing))
        table = count(length, moving, start, coda, blind)
        for f in range(30):
            assert table[f].tolist() == plain(length[f], moving[f], start[f], coda[f], blind[f]), f
            checked += 1
    # Approaches noted 8 s and 18 s after a coda are placed 5 s and 15 s after it: one fresh, one older.
    none = np.zeros((1, 200), bool)
    noted, coda = none.copy(), none.copy()
    noted[0, [50, 120]] = coda[0, [42, 102]] = True
    moving, start = earlier(noted, noted)
    assert np.nonzero(start[0])[0].tolist() == [47, 117]
    table = count(np.array([200]), moving, start, coda, none)
    assert table[0, 0, 1] == 1 and table[0, 3, 3] == 1 and table[0, :, [1, 3]].sum() == 2
    # Logs with nothing to compare must never come out as "no" or "yes".
    length, day, nearing, touching, coda = simulate(rng, 200, 30, 90, 0.05, 0.02)
    moving, start = nearing | touching, begins(nearing)
    none, full = np.zeros_like(coda), np.arange(coda.shape[1]) < length[:, None]
    short = np.zeros((32, 30), bool)  # 32 starts on 8 days, all after a fresh coda, and no second after an older one
    call, move = short.copy(), short.copy()
    call[:, 21] = move[:, 29] = True
    empty = {
        "all blind": (day, length, moving, start, coda, full),
        "no moves": (day, length, none, none, coda, none),
        "touches but no approaches": (day, length, touching, none, coda, none),
        "no codas": (day, length, moving, start, none, none),
        "a coda every second": (day, length, moving, start, full, none),
        "one day only": (np.zeros(200, int), length, moving, start, coda, none),
        "no older codas": (np.arange(32) % 8, np.full(32, 30), move, move, call, short),
    }
    for name, (d, *log) in empty.items():
        assert judge(d, *both(*log), rng, 200)[0] == "cannot tell", name
    assert judge(day, *both(length, moving, start, coda, none), rng, 200)[1]["enough"], (
        "the full log must be large enough"
    )
    # A log written to files and read back is the same log.
    with tempfile.TemporaryDirectory() as folder:
        write_example(folder)
        length, day, moving, approach, _, coda, _ = read_log([f"{folder}/{n}.csv" for n in ("films", "moves", "codas")])
    made = example()
    assert (length == made[0]).all() and (moving[:, :-1] == (made[2] | made[3])).all()
    assert (approach[:, :-1] == begins(made[2])).all() and (coda[:, :-1] == made[4]).all()
    # Rows that a decimal comma has split, times that are no numbers, and moves that stop before they start.
    with tempfile.TemporaryDirectory() as folder:
        for row in ("f,approach,40,5,55", 'f,approach,"40,5",55', "f,approach,,55", "f,approach,55,40"):
            pathlib.Path(f"{folder}/moves.csv").write_text(f"film,kind,start_s,stop_s\n{row}\n", encoding="utf-8")
            try:
                taken = rows(f"{folder}/moves.csv", "film", "start_s")
            except SystemExit:
                continue
            raise AssertionError(f"taken as {taken}")
    # Logs put together from their counts give the same answer as logs put together film by film.
    logs = []
    with tempfile.TemporaryDirectory() as folder:
        paths = [f"{folder}/{log}.csv" for log in range(3)]
        for log, path in enumerate(paths):
            length, day, nearing, touching, coda = simulate(rng, 150, 20, 90, 0.05, 0.01 * 2**log, effect=2.0)
            placed, noted = both(length, nearing | touching, begins(nearing), coda, np.zeros_like(coda))
            write_counts(path, day, placed, noted)
            logs.append((1000 * log + day, placed, noted))
        from_counts = read_counts(paths)
    film_by_film = [np.concatenate(x) for x in zip(*logs, strict=True)]
    first, second = (judge(*x, np.random.default_rng(1), 200) for x in (from_counts, film_by_film))
    assert first == second and first[1]["enough"]
    print(
        f"self-test passed: {checked} films counted twice, one planted case, {len(empty)} logs with nothing to compare, "
        f"{len(logs)} logs put together from their counts"
    )


def rows(path, *columns):
    with open(path, encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        if set(columns) - set(table.fieldnames or ()):
            raise SystemExit(f"{path} needs the columns {', '.join(columns)}, separated by commas")
        listed = list(table)
    for r in listed:
        try:
            # Columns in _s are times. A decimal comma, as in 40,5, splits one into two fields and shifts the others.
            times = {k: float(v or "") for k, v in r.items() if k is None or k.endswith("_s") and (v or k != "stop_s")}
            fits = all(0 <= x < np.inf for x in times.values())
        except (TypeError, ValueError):
            fits = False
        if not fits:
            raise SystemExit(f"{path}: times must be numbers such as 95 or 95.4, with a point: {r}")
        if times.get("stop_s", np.inf) < times.get("start_s", 0):
            raise SystemExit(f"{path}: this stops before it starts: {r}")
    return listed


def read_log(paths):
    films = {}
    for r in rows(paths[0], "film", "day", "length_s"):
        if r["film"] in films:
            raise SystemExit(f"this film is listed twice in {paths[0]}: {r}")
        films[r["film"]] = (r["day"], float(r["length_s"]))
    at = {name: i for i, name in enumerate(sorted(films))}
    length = np.array([int(films[name][1]) for name in at])
    moving, approach, touch, coda, blind = (np.zeros((len(at), length.max() + 1), bool) for _ in range(5))

    def second(row, key):
        if row["film"] not in films or not 0 <= float(row[key]) <= films[row["film"]][1]:
            raise SystemExit(f"this row does not fit any film in {paths[0]}: {row}")
        return at[row["film"]], int(float(row[key]))

    moves = rows(paths[1], "film", "kind", "start_s", "stop_s")
    for r in sorted(moves, key=lambda r: (int(float(r["start_s"])), r["kind"])):
        i, a = second(r, "start_s")
        if r["kind"] not in ("approach", "touch"):
            raise SystemExit(f"kind must be approach or touch: {r}")
        if r["kind"] == "approach":
            approach[i, a] |= not moving[i, a]
        else:
            touch[i, a] |= not moving[i, max(a - REST, 0) : a + 1].any()
        moving[i, a : max(a + 1, second(r, "stop_s")[1] if r["stop_s"] else 0)] = True
    for r in rows(paths[2], "film", "start_s"):
        coda[second(r, "start_s")] = True
    for r in rows(paths[3], "film", "start_s", "stop_s") if len(paths) > 3 else []:
        i, a = second(r, "start_s")
        blind[i, a : second(r, "stop_s")[1] + 1] = True
    return length, np.array([films[name][0] for name in at]), moving, approach, touch, coda, blind


def example():
    """A made-up log in which a coda triples the rate of new approaches."""
    return simulate(np.random.default_rng(77), 500, 72, 86, 0.05, 0.02, effect=3.0)


def write_example(folder):
    out = pathlib.Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    length, day, nearing, touching, coda = example()
    names = [f"f{i:03d}" for i in range(length.size)]
    moves = []
    for kind, run in (("approach", nearing), ("touch", touching)):
        for i, s in zip(*np.nonzero(begins(run)), strict=True):
            stop = s + 1
            while stop < length[i] and run[i, stop]:
                stop += 1
            moves.append((names[i], kind, s, stop))
    files = {
        "films": [("film", "day", "length_s"), *zip(names, (f"d{d:02d}" for d in day), length, strict=True)],
        "moves": [("film", "kind", "start_s", "stop_s"), *sorted(moves, key=lambda m: (m[0], m[2]))],
        "codas": [("film", "start_s"), *((names[i], s) for i, s in zip(*np.nonzero(coda), strict=True))],
        "blind": [("film", "start_s", "stop_s"), ("f003", 5, 20), ("f010", 0, 12)],
    }
    for name, table in files.items():
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(table)
    return ", ".join(f"{n}.csv ({len(x) - 1} rows)" for n, x in files.items())


COUNTS = ("day", "starts", "class", "fresh_s", "fresh_starts", "older_s", "older_starts")


def write_counts(path, day, placed, noted):
    with open(path, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(COUNTS)
        for i, d in enumerate(np.unique(day), 1):
            for starts, table in (("placed", placed), ("noted", noted)):
                out.writerows((i, starts, j, *row) for j, row in enumerate(table[day == d].sum(0)))


def read_counts(paths):
    """The tables of one or more logs, with one row per filming day. Days of different logs are kept apart."""
    day, tables = [], []
    for log, path in enumerate(paths):
        listed = rows(path, *COUNTS)
        cells = {(int(r["day"]), r["starts"], int(r["class"])): [int(r[c]) for c in COUNTS[3:]] for r in listed}
        kinds, classes = ("placed", "noted"), range(len(EDGES) + 2)
        days = range(1, len(listed) // (len(kinds) * len(classes)) + 1)
        if (
            len(listed) != len(cells)
            or set(cells) != {(d, k, j) for d in days for k in kinds for j in classes}
            or not days
        ):
            raise SystemExit(f"{path} is not a complete table of counts")
        day.append(10**6 * log + np.array(days))
        tables.append(np.array([[[cells[d, k, j] for j in classes] for d in days] for k in kinds]))
    return np.concatenate(day), *np.concatenate(tables, 1)


def report(day, placed, noted):
    say, first, second = judge(day, placed, noted, np.random.default_rng(20261222), 2000)
    print(f"starts expected in the rarer kind of seconds: {first['expected']:.1f} (at least {MIN_EXPECTED} are needed)")
    print(f"days with starts: {first['days']} (at least {MIN_DAYS} are needed)")
    for name, v in ((f"starts placed {BACK} s earlier", first), ("starts as noted", second)):
        found = f"{v['ratio']:.2f} ({v['lo']:.2f} to {v['hi']:.2f})" if v["expected"] else "nothing to compare"
        print(f"new approaches after a fresh coda against an older one, {name}: {found}")
    print(f"verdict: {say}")


def score(paths, counts):
    length, day, moving, approach, touch, coda, blind = read_log(paths)
    placed, noted = both(length, moving, approach, coda, blind)
    print("day  films  codas  approaches  touches without one | fresh: seconds, starts | older: seconds, starts")
    for name, m in [*((d, day == d) for d in np.unique(day)), ("all days", np.full(day.size, True))]:
        t1, a, t0, b = placed[m].sum((0, 1))
        print(f"{name}  {m.sum()}  {coda[m].sum()}  {approach[m].sum()}  {touch[m].sum()} | {t1}, {a} | {t0}, {b}")
    if counts:
        write_counts(counts, day, placed, noted)
    report(day, placed, noted)


def together(paths):
    day, placed, noted = read_counts(paths)
    print(f"logs: {len(paths)}, filming days: {day.size}")
    report(day, placed, noted)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--example", metavar="DIR")
    ap.add_argument("--log", nargs="+", metavar="CSV")
    ap.add_argument(
        "--counts", metavar="CSV", help="with --log: also write the table that is needed to put logs together"
    )
    ap.add_argument("--together", nargs="+", metavar="CSV")
    ap.add_argument("--simulate", action="store_true")
    ap.add_argument("--runs", type=int, default=500)
    ap.add_argument("--scale", type=int, default=1, help="multiply films, days and codas of the made-up logs")
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    if a.self_test:
        self_test()
    if a.example:
        print("wrote", write_example(a.example))
    if a.log:
        if len(a.log) not in (3, 4):
            ap.error("--log needs films.csv, moves.csv, codas.csv and, if there is one, blind.csv")
        score(a.log, a.counts)
    if a.together:
        together(a.together)
    if a.simulate:
        run_simulation(a.runs, a.scale, a.procs)


if __name__ == "__main__":
    main()
