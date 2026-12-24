"""Synthetic boundary checks for the frozen T-89 rate model."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from positive_rate import Episode, Row, activity, build_episodes, complete, coverage_ceiling, score


def rows(n, labels=None, buzz=0):
    out = []
    for i in range(n):
        label = 'Baseline' if labels is None else labels[i]
        out.append(Row(i+2, 'T', i*60, buzz, '1', label))
    return out


# Five-minute bins and exact consecutive-minute coverage.
assert [activity(rows(k, buzz=1)) for k in (0, 1, 2, 5)] == ['0', '1', '2+', '2+']
assert complete(rows(6))
assert not complete(rows(5))
gapped = rows(6)
gapped[5] = Row(7, 'T', 360, 0, '1', 'Baseline')
assert not complete(gapped)

# Exactly 20 eligible reference minutes scores; 19 abstains. Future baseline is excluded.
def one_exposure(n):
    block = rows(n) + [Row(n+2, 'T', n*60, 0, '1', 'MFAS')]
    block += [Row(n+3+j, 'T', (n+1+j)*60, 1, '1', 'Baseline') for j in range(30)]
    return build_episodes({'T': block})[0]
assert one_exposure(24).exclusion == 'baseline<20'
episode = one_exposure(25)
assert episode.exclusion == '' and episode.baseline_n == 20 and episode.baseline_b == 0
assert episode.expected == Fraction(1, 22)

# Episode and prior-history gaps remain unknown, never zero-buzz observations.
block = rows(25) + [Row(27, 'T', 1500, 0, '1', 'MFAS'), Row(28, 'T', 1620, 0, '1', 'MFAS')]
assert build_episodes({'T': block})[0].exclusion == 'gap_in_episode'
block = rows(25) + [Row(27, 'T', 1560, 0, '1', 'MFAS')]
assert build_episodes({'T': block})[0].exclusion == 'incomplete_prior'
assert build_episodes({'T': [Row(2, 'T', 0, 0, '1', 'MFAS')]})[0].exclusion == 'unobservable_start'

# Two independent tags give the exact four-assignment sign-flip tail.
def case(tag):
    return Episode(tag, 2, 'MFAS', 0, (Row(2, tag, 0, 0, '1', 'MFAS'),),
                   stratum='0', baseline_n=20, baseline_b=10, observed=0, expected=Fraction(1))
result = score([case('A'), case('B')], ('MFAS',), bootstrap=False)
assert result['p'] == .25 and result['O'] == 0 and result['E'] == 2
zero_baseline = [Row(2, 'T', 0, 0, '1', 'MFAS'), Row(3, 'T', 60, 0, '1', 'post MFAS'),
                 Row(4, 'T', 120, 0, '1', 'MFAS')]
assert coverage_ceiling({'T': zero_baseline}, build_episodes({'T': zero_baseline})) == (1, 0, 1)
print('positive_rate: 17 synthetic boundary assertions passed')
