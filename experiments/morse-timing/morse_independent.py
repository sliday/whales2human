"""Independent integer check. Usage: python3 -I morse_independent.py DATA_DIR"""
import csv
import hashlib
import itertools
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path

TAGS = "106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split()
FILES = {
    "retagged.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
SYMBOLS = (".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. "
           "--.- .-. ... - ..- ...- .-- -..- -.-- --.. "
           "----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.").split()


def micros(s):
    return int((Decimal(s)*1000000).to_integral_value(rounding=ROUND_HALF_UP))


def runs(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[path.name]:
        raise ValueError(f"Check file revision: {path.name}")
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream)):
            if r["REC"][2:6] in TAGS:
                data[r["REC"], int(r["Whale"])].append((Decimal(r["TsTo"]), i, r))
    for key in sorted(data):
        rows = sorted(data[key])
        seq = []
        for (start, _, r), (following, _, _) in zip(rows, rows[1:]):
            n = int(r["nClicks"])
            duration = micros(r["Duration"])
            pause = micros(following) - micros(start) - duration
            values = [r.get("ICI"+str(j)) for j in range(1, n)]
            gaps = tuple(micros(v) if v else 0 for v in values)
            if (n >= 1 and duration >= 0 and all(g > 0 for g in gaps)
                and abs(sum(gaps)-duration) <= 2000 and 0 < pause <= 10000000):
                seq.append((gaps, pause))
            else:
                if len(seq) >= 3:
                    yield key[0][2:6], seq
                seq = []
        if len(seq) >= 3:
            yield key[0][2:6], seq


@lru_cache(maxsize=50000)
def candidates(coda, onset, pauses, tol):
    # For tolerance tol/10, use 840*(100-tol**2)/10 times the clock.
    # This transforms the admissible intervals into exact integer bounds.
    gaps, silence = coda
    answers = []
    for spelling in SYMBOLS:
        if len(spelling) != len(gaps) + onset:
            continue
        targets = [1 if sign == "." else 3 for sign in spelling]
        last = targets.pop() if onset else 0
        for space in ([3, 7] if pauses else [None]):
            scaled = [g*(840//(m+onset)) for g, m in zip(gaps, targets)]
            if pauses:
                scaled.append(silence*(840//(last+space)))
            lower = max(scaled, default=0)*(10-tol)
            upper = min(scaled, default=10**30)*(10+tol)
            if lower <= upper:
                answers.append((lower, upper, spelling))
    return answers


def fit(triple, onset, pauses, tol):
    letters = [candidates(c, onset, pauses, tol) for c in triple]
    found = False
    for option in itertools.product(*letters):
        lo, hi, symbols = zip(*option)
        if max(lo) <= min(hi) and len(set("".join(symbols))) == 2:
            found = True
            if symbols == ("...", "---", "..."):
                return True, True
    return found, False


def symbols(triple):
    """Post-score diagnostic only: all valid onset spellings at 20%."""
    alphabet = dict(zip(SYMBOLS, "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"))
    words = set()
    for option in itertools.product(*(candidates(c, True, True, 2) for c in triple)):
        lo, hi, letters = zip(*option)
        if max(lo) <= min(hi) and len(set("".join(letters))) == 2:
            words.add("".join(alphabet[x] for x in letters))
    return "/".join(sorted(words))


def check(path):
    results = defaultdict(Counter)
    data = list(runs(path))
    for mode in ("onset", "gap"):
        for tag, seq in data:
            for i in range(len(seq)-2):
                windows = seq[i:i+3]
                counts = results[mode]
                counts["total"] += 1
                counts["disjoint"] += i%3 == 0
                counts[tag+"_windows"] += 1
                for tol in (1, 2, 3):
                    ok, sos = fit(windows, mode == "onset", True, tol)
                    counts["fits_"+str(10*tol)] += ok
                    counts["SOS_"+str(10*tol)] += sos
                    if tol == 2:
                        counts["disjoint_fits"] += ok and i%3 == 0
                        counts[tag+"_fits"] += ok
                if mode == "onset":
                    spelling = symbols(windows)
                    if spelling:
                        counts["posthoc_"+spelling] += 1
                weak, weak_sos = fit(windows, mode == "onset", False, 2)
                counts["no_pause"] += weak
                counts["no_pause_SOS"] += weak_sos
    return results


if __name__ == "__main__":
    for model in (False, True):
        s = ((2, 2), 4) if model else ((1, 1, 1), 3)
        o = ((4, 4), 6) if model else ((3, 3, 3), 3)
        assert fit((s, o, s), model, True, 2) == (True, True)
        assert fit((s, o, (s[0], 200)), model, True, 2) == (False, False)
    print(json.dumps({f: check(Path(sys.argv[1])/f) for f in FILES}, indent=2))
