"""T-1573. Could changing who counts as the listener rescue T-1372?"""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from clocks import (best_row, choices, conflicts, constant_rate, describe, limits,
                    pair_text, report, required_ppm, savings, selected, slope_limits)
from forecast import read, issues, timing, old, check_windows
from selftest import check
from travel import movement


def losses(current, ids, kind='now', step=10., speed=1., along=False):
    def one(n, c):
        p, target = current[n, c, kind]
        return [abs(p.depth(s, speed, along) - target) for s in (0, step)]
    return np.array([[one(n, c) for c in (0, 1)] for n in ids])


def historical(current, rows, ids, opening):
    for r, labels, expected in [
        (0, opening, (42.03666, 36.88876)),
        (1, ~opening, (32.54, 32.84))
    ]:
        trial = losses(current, ids, speed=.5)
        for record in rows[r]:
            n = ids.index(record['run'])
            v = [abs(record[k] - record['target']) for k in ('history', 'away')]
            np.testing.assert_allclose(trial[n, int(labels[n])], v, rtol=0, atol=1e-10)
        e = selected(labels, trial)
        print('T-1372 half speed, reversed' if r else 'T-1372 half speed', e)
        assert np.allclose(e, expected, rtol=0, atol=(.005 if r else .000005))
    for kind, speed, ref in [('before', .5, [45.80, 43.81]), ('now', 1., [19.98, 20.56])]:
        e = selected(opening, losses(current, ids, kind=kind, speed=speed))
        print('T-1372', kind, speed, e)
        np.testing.assert_allclose(e, ref, rtol=0, atol=.005)


def unrestricted(err, opening):
    gain = err[:, :, 0] - err[:, :, 1]
    original = gain[np.arange(len(err)), opening.astype(int)]
    possible = np.sort(gain.max(axis=1) - original)[::-1]
    best = (original.sum() + np.r_[0., possible.cumsum()]) / len(err)
    print('Original improvement / tie / loss', sum(original > 0), sum(original == 0),
          sum(original < 0))
    ordering = np.argsort(-(gain.max(axis=1) - original), kind='stable')
    for k in range(5):
        x = opening.copy()
        x[ordering[:k]] = gain.argmax(axis=1)[ordering[:k]]
        assert abs(np.subtract(*selected(x, err))-best[k]) < 1e-8
        report(f'Free, at most {k} changes', x, err)
    for name, x in [('original', opening), ('reverse', ~opening),
                    ('worst free', gain.argmin(axis=1)), ('best free', gain.argmax(axis=1))]:
        report(name, x, err)
    print('Free, fewest changes to reach 2', next((k for k, v in enumerate(best) if v >= 2), None))
    allow = fallback(err)
    report('Abstain with original names', opening, allow)
    report('Abstain with free names', gain.argmax(axis=1), allow)


def fallback(err):
    # On skipped cases the prediction stays at full speed, saving zero.
    allow = err.copy()
    allow[:, :, 1] = err.min(axis=2)
    return allow


def arithmetic(ids, bad, legal, err, opening):
    """Independent short upper bounds. All indices below are T-1372 stretch numbers."""
    gains = err[:, :, 0] - err[:, :, 1]
    free = gains.max(axis=1)
    gap = abs(gains[:, 0] - gains[:, 1])
    costs = []
    # A on the first and B on the second would win separately, but conflict.
    for u, v in [(31, 23), (37, 26), (39, 19)]:
        i, j = ids.index(u), ids.index(v)
        assert gains[i, 0] > gains[i, 1] and gains[j, 1] > gains[j, 0] and bad[i, j]
        costs.append(min(gap[i], gap[j]))
    print('Best free sum / disjoint costs', round(free.sum(), 6), np.round(costs, 6))
    top = (free.sum() - sum(costs))/len(ids)
    assert abs(top - savings(legal, err).max()) < 1e-8

    i = ids.index(33)
    locks = [ids.index(n) for n in (23, 32, 33, 35)]
    assert not opening[i] and all(j == i or bad[i, j] for j in locks)
    penalty = free[locks] - gains[locks, 0]
    bound = (free.sum() - penalty.sum() - sum(costs[1:]))/len(ids)
    assert abs(bound - savings(legal[~legal[:, i]], err).max()) < 1e-8
    print('Keeping A on 33: costs for 23 32 33 35', penalty.round(6))
    report('Bound', best_row(legal[~legal[:, i]], err), err)
    for label in (0, 1):
        print('  33 caller', 'ab'[label], 'errors', pair_text(*err[i, label]))

    four = [ids.index(n) for n in (19, 26, 33, 35)]
    example = opening.copy()
    assert not example[four].any()
    example[four] = True
    assert (legal == example).all(axis=1).any()
    held = (free.sum() - (free[four] - gains[four, 0]).sum())/len(ids)
    assert np.subtract(*selected(example, err)) >= 2
    report('Four changes, other names fixed', example, err)
    fixed = gains.argmax(axis=1)
    fixed[four] = 0
    assert abs(np.subtract(*selected(fixed, err))-held) < 1e-8
    report('Keeping the four, free ceiling', fixed, err)


def decisive(ids, rows, err, opening):
    """Post-plan. In which cases do all assignments reaching 2 m reverse the vote?"""
    values = savings(rows, err)
    good = rows[values >= 2]
    if not len(good):
        return
    same = rows == opening
    forced = (good != opening).all(axis=0)
    print('Required reversals', [n for i, n in enumerate(ids) if forced[i]])
    for i in np.flatnonzero(forced):
        report(f'  Keep {ids[i]}: maximum', best_row(rows[same[:, i]], err), err)
    if not forced.any():
        checks = [(ids[i], ids[j]) for i, j in combinations(range(len(ids)), 2)
                  if not np.any(same[:, i] & same[:, j] & (values >= 2))]
        print('Pairs sufficient if both original choices are right', checks)


def untimed(bad, i):
    """Keep the forecast score but remove all timing restrictions at i."""
    e = bad.copy()
    e[i, :] = e[:, i] = False
    return choices(e)


def verify_names(ids, err, opening, bad, rows, loose):
    """After scoring. Which original names could rule out 2 m despite one timing error?"""
    k = ids.index(33)
    locks = [ids.index(x) for x in ((19, 26, 33) if loose else (33,))]
    assert not opening[locks].any()
    possible = np.zeros_like(bad)
    bounds = []
    for i, n in enumerate(ids):
        trial = untimed(bad, i)
        score = savings(trial, err)
        # A pair can keep both its names with an error elsewhere if at
        # least one successful row agrees on both. Boolean matrix product.
        same = trial[score >= 2] == opening
        same[:, i] = False
        possible |= same.T @ same
        keep = ~trial[:, locks].any(axis=1)
        r = best_row(trial[keep], err, score[keep])
        if not loose and i == k:
            report('Keep A on 33, invalidate its timing', r, err)
            continue
        base, adjusted = selected(r, err)
        bounds.append((base-adjusted, n, base, adjusted))
    print('Hold names on', [ids[x] for x in locks], 'timing exemptions allowing 2 m',
          [n for gain, n, *_ in bounds if gain >= 2])
    for _, n, base, adjusted in sorted(bounds, reverse=True)[:2]:
        print('  Exempt', n, pair_text(base, adjusted))
    if loose:
        wins = rows[savings(rows, err) >= 2]
        assert (wins == opening).any(axis=0).all()
        keep = ~rows[:, [ids.index(19), k]].any(axis=1)
        report('Keep 19 and 33, no exemptions', best_row(rows[keep], err), err)
        assert possible.all()
        print('Every pair of votes permits a success with one exemption elsewhere')


def optimal_steps(ids, current, rows, opening):
    knots = {0.}
    for n in ids:
        for c in (0, 1):
            p, z = current[n, c, 'now']
            if p.away:
                for value in (0, z):
                    knots.add(max(0., p.away*(value-p.z-p.change)))
    # Between knots every assignment has a linear score. On the last ray
    # every adjusted depth is either fixed or increasing beyond the target,
    # so no assignment can score higher farther out.
    points, voted = [], []
    for step in sorted(knots):
        trial = losses(current, ids, step=step)
        points.append((savings(rows, trial).max(), step))
        voted.append((np.subtract(*selected(opening, trial)), step))
    best, s = max(points)
    ties = [k for a, k in points if abs(a-best) < 1e-9]
    print('Maximizing knots with changed names', np.round(ties, 6))
    peak = max(a for a, _ in voted)
    fixed_ties = [k for a, k in voted if abs(a-peak) < 1e-9]
    report(f'Original names, maximum at {min(fixed_ties):.6f} and {max(fixed_ties):.6f} m',
           opening, losses(current, ids, step=min(fixed_ties)))
    trial = losses(current, ids, step=s)
    winner = best_row(rows, trial)
    report(f'Common step: {len(knots)} knots, example maximum at {s:.6f} m', winner, trial)
    # One assignment works on all knots between these endpoints. Between
    # knots its savings are linear and no other assignment beats the bound.
    for k in sorted(knots):
        if min(ties) <= k <= max(ties):
            assert abs(np.subtract(*selected(winner, losses(current, ids, step=k)))-best) < 1e-9


def deletions(ids, err, bad, runs):
    times = np.array([runs[n-1][11, 0] for n in ids])
    blocks = np.cumsum(np.diff(times, prepend=times[0]) > 600)
    for label, group in [('stretch', np.arange(len(ids))), ('block', blocks)]:
        scores = []
        for k in np.unique(group):
            keep = group != k
            rows = choices(bad[np.ix_(keep, keep)])
            gone = [n for i, n in enumerate(ids) if not keep[i]]
            e = selected(best_row(rows, err[keep]), err[keep])
            scores.append((e[0]-e[1], gone, tuple(e)))
        print(label, len(scores), 'omissions, reoptimized')
        for which, key in [('low', min), ('high', max)]:
            extreme = key(value for value, _, _ in scores)
            ties = [(gone, e) for value, gone, e in scores if abs(value-extreme) < 1e-9]
            print(' ', which, 'ties', len(ties))
            for gone, e in ties:
                print('    removed', gone, 'kept', len(ids)-len(gone), pair_text(*e))


def controls(ids, opening, current, bad, rows, err):
    for key, test in [
        ('half speed', losses(current, ids, speed=.5)),
        ('along own motion', losses(current, ids, along=True)),
        ('pre-opening velocity', losses(current, ids, kind='early')),
        ('minute before', losses(current, ids, kind='before'))
    ]:
        report(key+' original', opening, test)
        describe(key, rows, test, opening)
    for kind in ('matched', 'issue_match'):
        # Primary control: 3–60 min to control outcome. Also anchor at its issue.
        keep = [i for i, n in enumerate(ids) if all((n, c, kind) in current for c in (0, 1))]
        sample = [ids[i] for i in keep]
        print(kind, 'lost by caller',
              [sum((n,c,kind) not in current for n in ids) for c in (0, 1)],
              'distinct comparison minutes',
              [len({current[n,c,kind][0].time for n in sample}) for c in (0, 1)])
        print('Distinct control minutes with original names',
              len({current[n,int(opening[i]),kind][0].time for i,n in zip(keep,sample)}))
        if keep:
            legal = choices(bad[np.ix_(keep, keep)])
            for name, test in [('real', err[keep]), (kind, losses(current, sample, kind))]:
                report(name+' original', opening[keep], test)
                describe(name, legal, test, opening[keep])


def check_clocks(ids, err, opening, t, d, z):
    for ms in (1, 10, 20):
        for ppm in (0, 50, 100):
            bad = conflicts(t, *limits(d, ms), ppm)
            legal = choices(bad)
            describe(f'{ms} ms {ppm} ppm, {bad.sum()} conflicts', legal, err, opening)
            movement(ids, legal[savings(legal, err) >= 2], t, d, ms, ppm)
            if (ms, ppm) == (1, 50):
                print('Same displacement check on the opening vote alone')
                movement(ids, opening[None, :], t, d)
                for n in (26, 35):
                    print('Displacement check without timing at', n)
                    k = ids.index(n)
                    trial = untimed(bad, k)
                    movement(ids, trial[savings(trial, err) >= 2], t, d, exempt=k)
            holds = legal[:, ids.index(33)] == opening[ids.index(33)]
            fixed = savings(legal[holds], err)
            report(f'  Keep 33: {sum(fixed >= 2)} successes, ceiling',
                   best_row(legal[holds], err, fixed), err)
    print('Twelfth mark: negative depths', int((z < 0).sum()), 'below -5', int((z < -5).sum()))
    for ms, ppm in [(1, 50), (20, 100)]:
        for depth in (None, z):
            name = f'{ms} ms {ppm} ppm' + (' and depth' if depth is not None else '')
            if depth is not None and np.min(depth) < -5:
                print(name, 'impossible')
                continue
            lo, hi = limits(d, ms, depth)
            bad = conflicts(t, lo, hi, ppm)
            legal = choices(bad)
            if ms == 1:
                j = ids.index(33)
                print(name, 'A lower and B upper at 33 (s)', round(lo[j], 7), round(hi[j], 7))
                print('Neither label at zero correction', int(sum((lo > 0) & (hi < 0))))
            print(name, int(bad.sum()), 'conflicts')
            describe(name, legal, err, opening)
            decisive(ids, legal, err, opening)
            if depth is None:
                verify_names(ids, err, opening, bad, legal, loose=(ppm == 100))
            if ms == 1:
                # Post-score. Only choices already reaching the goal can
                # still do so as the rate bound decreases.
                good = legal[savings(legal, err) >= 2]
                if len(good):
                    minimum = min(required_ppm(v, t, lo, hi) for v in good)
                    print(name, 'minimum drift allowance (ppm)', round(minimum, 7))
                    left, right = slope_limits(good, t, lo, hi, ppm)
                    for row, lower, upper in zip(good, left, right):
                        if lower <= upper:
                            span = np.round(np.array([lower, upper])*1e6, 6)
                            report(f'  feasible constant slopes (ppm) {span}', row, err)
                rigid = constant_rate(legal, t, lo, hi, ppm)
                describe(name+' one rate', rigid, err, opening)


def ambiguity(args):
    """Post-score check for marks used with more than one partner."""
    _, _, runs, cache, x, y = args
    partners = [{}, {}]
    for _, pairs in cache:
        for t, d in pairs:
            partners[0].setdefault(t, set()).add(t+d)
            partners[1].setdefault(t+d, set()).add(t)
    a, b = ({stamp for stamp, links in table.items() if len(links) > 1}
            for table in partners)
    unique = [(end, [(t, d) for t, d in pairs if t not in a and t+d not in b])
              for end, pairs in cache]
    check = old.chains(unique, np.inf)
    assert len(check) == len(runs)
    assert all(np.array_equal(g[:12], h[:12]) for g, h in zip(check, runs))
    print('Multiple partners on A / B, retained pairs, unchanged prefixes',
          len(a), len(b), sum(map(len, check)), len(check))
    for i, g in enumerate(runs, 1):
        if any(t in a or t+d in b for t, d in g):
            print('Stretch with competing marks', i)


def slips(ids, runs, x, y):
    tally = [0, 0, 0]
    n_test = 0
    for n in ids:
        t, d = runs[n-1][11]
        i, j = np.argmin(abs(x-t)), np.argmin(abs(y-(t+d)))
        assert abs(x[i]-t) < 1e-8 and abs(y[j]-t-d) < 1e-8
        if i+4 >= len(x) or j < 1 or j+5 >= len(y):
            continue
        n_test += 1
        gaps = np.diff(x[i:i+5])
        for k, b in enumerate((j-1, j, j+1)):
            tally[k] += int(np.min(gaps) > .2 and -3 <= y[b]-x[i] < 3 and
                            np.max(abs(gaps-np.diff(y[b:b+5]))) < .002)
    print('Four gaps from mark 12, previous / actual / next B', n_test, tally)
    for seconds in (-60, 60):
        print('Decoy seconds / stretches', seconds,
              len(old.chains(old.prefixes(x, y+seconds), np.inf)))


def chronology(ids, opening, current, runs, shift=0):
    for group, labels in [('opening', opening), ('reverse', ~opening)]:
        lead, prior, ongoing, up = [], 0, 0, 0
        for n, c in zip(ids, labels):
            v = current[n, int(c), 'now'][0]
            ongoing += int(v.away * v.change > 0)
            up += int(v.away < 0)
            pre, end = current[n, int(c), 'before']
            prior += int(pre.away * (end - pre.z) > 0)
            t, d = runs[n-1][11]
            lead.append(v.time - old.ORIGIN - shift - (t if c else t+d))
        overlap = np.minimum(60, lead)
        print(group, 'receipt to issue s', round(min(lead), 3), round(max(lead), 3),
              'whole history minute after receipt', sum(x > 60 for x in lead),
              'mean seconds after receipt', round(float(overlap.mean()), 3),
              'moving away in pretest minute', prior)
        print(group, 'already moving away in last minute', ongoing, 'upward shifts', up)
        print(group, 'receipt to issue on 33 (s)', round(lead[ids.index(33)], 6))


def run(root):
    args = read(root)
    data, _, runs, _, x, y = args
    # Post-plan resolution check. A grid in the printed table is no
    # calibration of sensor error, clock agreement or travel time.
    for stream in data:
        stamps = stream[3]
        residual = abs(stamps - np.rint(stamps*120000)/120000)
        print('Within 2 ns of a 1/120000-second grid', int(sum(residual < 2e-9)), len(stamps))
    print('Rebuilt 50 stretches, 2050 pairs, 30 opening votes')
    rows, ids, opening, current = issues(args)
    check_windows(args, ids, current)
    t, d, z = timing(data, runs, ids)
    bad = conflicts(t, *limits(d))
    print('Timing conflicts', int(bad.sum()), 'stretch numbers', ids)
    chronology(ids, opening, current, runs)
    historical(current, rows, ids, opening)
    err = losses(current, ids)
    unrestricted(err, opening)
    legal = choices(bad)
    describe('one clock', legal, err, opening, witness=True)
    arithmetic(ids, bad, legal, err, opening)
    # At each time lo <= hi without pressure. A skipped case can take a zero
    # gain for whichever name fits the clock. This keeps all 26 in the average.
    allow = fallback(err)
    report('Clock with abstentions', best_row(legal, allow), allow)
    free = []
    for i in range(len(ids)):
        errors = selected(best_row(untimed(bad, i), err), err)
        free.append((errors[0]-errors[1], ids[i], tuple(errors)))
    _, n, errors = max(free)
    print('Free any one case, best at', n, pair_text(*errors))
    controls(ids, opening, current, bad, legal, err)
    check_clocks(ids, err, opening, t, d, z)
    deletions(ids, err, bad, runs)
    optimal_steps(ids, current, legal, opening)
    ambiguity(args)
    slips(ids, runs, x, y)
    for move in (-1, 1):
        _, others, votes, now = issues(args, move)
        assert ids == others and np.array_equal(opening, votes)
        changed = sum(now[n,c,'now'][0].time != current[n,c,'now'][0].time
                      for n in ids for c in (0, 1))
        print('Shift origins s / changed issues', move, changed)
        chronology(ids, opening, now, runs, move)
        describe('shift', legal, losses(now, ids), votes)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Checks must be enabled')
    check()
    run(Path(sys.argv[1]))
