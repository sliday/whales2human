"""Post hoc audit of the registered depth screen and a zero-floor sensitivity."""

from bisect import bisect_left
from collections import defaultdict
from math import isfinite
from pathlib import Path
import runpy
import sys


def negative_depths(etab, mtab, rejects):
    depths = defaultdict(dict)
    starts = defaultdict(list)
    for tag, utc, depth, strokes in zip(*(mtab[column] for column in
            ('Tag_ID', 'Start_UTC', 'depth_first', 'fl_rate')), strict=True):
        depths[tag][utc] = (depth, strokes)
    for tag, session, start, focal in zip(*(etab[column] for column in
            ('Tag_ID', 'Session', 'Start_UTC', 'Focal')), strict=True):
        if focal:
            starts[tag, session].append(start)
    depths_used = (-8, -7, -6, -4, -3, -2, 0, 2)
    strokes_used = (-8, -7, -6, -4, -3, -2, 0, 1)
    negative = []
    after_only = []
    for (tag, mode), reason in sorted(rejects.items()):
        if reason != 'sensor coverage':
            continue
        rows = depths[tag]
        times = sorted(rows)
        start = min(starts[tag, mode])
        t = times[bisect_left(times, start)]
        used_depth = [(k, rows[t + 60*k][0]) for k in depths_used]
        used_strokes = [rows[t + 60*k][1] for k in strokes_used]
        if not all(d is not None and isfinite(d) for _, d in used_depth):
            raise ValueError('Missing or nonfinite depth in registered sensor exclusion')
        if not all(s is not None and isfinite(s) and s >= 0 for s in used_strokes):
            raise ValueError('Invalid stroke reading in registered sensor exclusion')
        rejected = [(k, d) for k, d in used_depth if d < 0]
        if not rejected:
            raise ValueError('Expected negative depth in registered sensor exclusion')
        negative.append(min(d for _, d in rejected))
        if all(t + 60*k >= start for k, _ in rejected):
            after_only.append((tag, mode))
    return negative, after_only


def main(path):
    frozen = runpy.run_path(str(Path(__file__).with_name('score.py')))
    independent = runpy.run_path(str(Path(__file__).with_name('check.py')))
    etab, mtab = frozen['read_release'](path)
    _, _, excluded, _, _ = frozen['score'](etab, mtab)
    negative, after_only = negative_depths(etab, mtab, excluded)
    print(f'{len(negative)}/{len(excluded)} passes excluded by negative depth alone; '
          f'minimum {min(negative):.6f} m; at or after onset only: {after_only}')

    def surface(depth):
        if depth is not None and isfinite(depth) and depth < 0:
            return 0.0
        return depth

    adjusted = mtab | {'depth_first': [surface(depth) for depth in mtab['depth_first']]}
    spans, accepted, exclusions, candidates, _ = frozen['score'](etab, adjusted)
    tags, effects = frozen['contrast'](spans, accepted)
    estimate, interval, _ = frozen['summaries'](effects)
    active = sum(value[0] for value in tags.values())
    ns_first = sum(value[1] for value in tags.values())
    print(f'{len(accepted)}/{candidates} eligible; {active} active and {len(tags)} silent '
          f'paired passes in {len(effects)} groups; silent first on {ns_first} tags')
    print(f'Onset {estimate[0, 0]:.6f}, 95% [{interval[0, 0, 0]:.6f}, {interval[1, 0, 0]:.6f}]; '
          f'lead {estimate[1, 0]:.6f}, 95% [{interval[0, 1, 0]:.6f}, {interval[1, 1, 0]:.6f}]')

    ex = list(independent['records'](etab, 'Tag_ID Session Start_UTC End_UTC Focal'))
    mx = list(independent['records'](adjusted, 'Tag_ID Start_UTC depth_first fl_rate Session'))
    independent_cases, _, _ = independent['estimate'](mx, ex)
    np = frozen['np']
    if (accepted.keys() != independent_cases.keys() or
            not all(np.allclose(accepted[key][2], independent_cases[key], atol=1e-8, rtol=0)
                    for key in accepted)):
        raise ValueError('Independent episode and residual reconstruction disagrees')
    print(f'Independent keys and residuals match all {len(accepted)} eligible passes; '
          f'{len(exclusions)} still excluded')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
