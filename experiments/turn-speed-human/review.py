"""Post hoc review checks for the secondary bootstrap and cross-game controls."""

from collections import Counter, defaultdict
from math import ceil, log
from pathlib import Path
import random
import runpy
from statistics import mean
import sys
from xml.etree import ElementTree
from zipfile import ZipFile


def recount(path):
    frozen = runpy.run_path(str(Path(__file__).with_name('run.py')))
    frozen['verify'](path, frozen['MAP_SHA'])
    labels = Counter()
    grouped = defaultdict(list)
    with ZipFile(path) as archive:
        for dialogue, quartet in sorted(frozen['components'](archive).items()):
            cases = list(frozen['matched'](frozen['parse'](archive, dialogue), Counter()))
            primary = defaultdict(list)
            pace = defaultdict(lambda: [[], []])
            for speaker, wh, _, fast, answer, _, end, _, target in cases:
                primary[speaker, wh].append((answer, target))
                pace[speaker, wh, fast][answer].append(end)
            moved_to = [target for cell in primary.values() if any(a for a, _ in cell)
                        for answer, target in cell if not answer]
            following_labels = {}
            for speaker in ('g', 'f'):
                address = f"{frozen['ROOT']}moves/{dialogue}.{speaker}.moves.xml"
                for move in ElementTree.fromstring(archive.read(address)).iter('move'):
                    following_labels[move.attrib['id']] = move.attrib['label']
            labels.update(following_labels[target] for target in moved_to)
            effects = [log(mean(control) / mean(answer)) for control, answer in pace.values()
                       if control and answer]
            if effects:
                grouped[quartet].append(mean(effects))
    return labels, [mean(grouped[key]) for key in sorted(grouped)]


def interval(effects, seed, count):
    rng = random.Random(seed)
    estimates = sorted(mean(rng.choices(effects, k=len(effects))) for _ in range(count))
    return tuple(estimates[ceil(p * count) - 1] for p in (.025, .975))


def main(path):
    labels, effects = recount(path)
    questions = {label: labels[label] for label in ('check', 'query_yn', 'query_w')}
    total = sum(labels.values())
    if total != 130 or questions != {'check': 25, 'query_yn': 22, 'query_w': 19}:
        raise SystemExit('Cross-game control counts differ from the review')
    print(f'Question controls {sum(questions.values())}/{total}: {questions}')
    print(f'Pace-adjusted end contrast {mean(effects):.6f} on {len(effects)} quartets; '
          f'boundary {log(1.10):.6f}')
    for seed, count in ((20261223, 10000), (20261224, 50000)):
        low, high = interval(effects, seed, count)
        print(f'Seed {seed}, {count} draws: [{low:.6f}, {high:.6f}]')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
