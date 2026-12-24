"""Post hoc #2456 sensitivity: drop only the held-click wrong-donor margin."""
import argparse
from collections import Counter
from inspect import getsource
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent


def without_margin(linker, expression):
    # Leave the registered linker on disk untouched and keep computing the margin.
    # The exact-block check forces a review if either source implementation changes.
    gate = (f'            if {expression} < .04:\n'
            '                counts["wrong_donor"] += 1\n'
            '                continue\n')
    source = getsource(linker)
    # The scorer nests its held-click loop one level deeper than the checker.
    if expression == 'margin':
        gate = ''.join('    ' + line for line in gate.splitlines(keepends=True))
    if source.count(gate) != 1:
        raise ValueError('the frozen wrong-donor gate changed')
    namespace = linker.__globals__.copy()
    exec(compile(source.replace(gate, '', 1), f'<{linker.__name__}: no donor margin>', 'exec'), namespace)
    return namespace[linker.__name__]


def evaluate(s07, s19a, independent):
    if independent:
        checker = runpy.run_path(str(HERE / 'check.py'))
        shared = checker['shared']
        linker = without_margin(checker['recount_links'], 'match - competitor')
        rows, counts, exclusions = shared.evaluate(s07, s19a, linker,
                                                    checker['recount_verdict'], checker['recount_early'])
    else:
        scorer = runpy.run_path(str(HERE / 'run.py'))
        linker = without_margin(scorer['link_train'], 'margin')
        rows, counts, exclusions = scorer['evaluate'](s07, s19a, linker)
    if any(arm['wrong_donor'] for arm in exclusions.values()):
        raise AssertionError('the ablated filter still rejected a wrong donor')
    return rows, counts


def report(rows, counts):
    print('Post hoc absence of the 0.04 wrong-donor margin; frozen verdict is not reevaluated.')
    print('Early-qualified codas:', counts['early_qualified'])
    for arm in ('late', 'pre', 'shared', 'shifted', 'fixed'):
        real = arm in ('late', 'pre')
        tally = Counter(qualified=0, recovered=0, crossed=0, joint=0)
        qualified_recs = set()
        gaps = []
        for crop, arms, recovered in rows:
            verdict = arms[arm]
            if verdict.qualified:
                tally['qualified'] += 1
                qualified_recs.add(crop.coda.rec)
            kept = verdict.qualified if real else recovered[arm]
            if kept:
                tally['recovered'] += not real
                tally['crossed'] += verdict.split
                tally['joint'] += verdict.witness
                gaps.append(verdict.separation)
        print(f'{arm}: {tally["qualified"]}/{len(rows)} qualified; '
              f'{len(qualified_recs)} qualifying RECs; '
              f'{tally["recovered"]}/{len(rows)} recovered; '
              f'{tally["crossed"]} crossed 4 us; {tally["joint"]} also escaped both vetoes'
              + (f'; maximum separation {max(gaps):.6f} us' if gaps else ''))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s07', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--check', action='store_true', help='Use the independent correlation and veto replay')
    args = parser.parse_args()
    report(*evaluate(args.s07, args.s19a, args.check))


if __name__ == '__main__':
    main()
