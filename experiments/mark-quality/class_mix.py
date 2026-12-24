"""Post hoc decomposition of the pooled rates, conditional on annotation."""
import json
from pathlib import Path
import sys
from noise_agreement import data, score


def composition(noise, folder):
    events, flow = data(noise, folder)
    binary = [e for e in events if e['automated']]
    cells = {}
    weights = {c: sum(e['category'] == c for e in binary) / len(binary) for c in ('a', 'i')}
    for level in ('0', '1'):
        rows = [e for e in binary if e['noise'] == level]
        result = {}
        for category in weights:
            group = [e for e in rows if e['category'] == category]
            count = sum(e['err'] for e in group)
            result[category] = dict(n=len(group), n_mismatch=count, rate=count / len(group),
                                    fraction=len(group) / len(rows))
        result['crude'] = sum(e['err'] for e in rows) / len(rows)
        result['standardized'] = sum(weights[c] * result[c]['rate'] for c in weights)
        cells[level] = result
    assert sum(cells[s]['a']['n_mismatch'] for s in cells) == 0
    assert len(binary) == 938 and len(events) == 1114
    return dict(binary_weights=weights, cells=cells,
                gains={k: cells['1'][k] - cells['0'][k] for k in ('crude', 'standardized')},
                within_i=score([e for e in binary if e['category'] == 'i']),
                unresolved=score([dict(e, err=int(not e['automated'])) for e in events],
                                 include_uncertain=True))


if __name__ == '__main__':
    print(json.dumps(composition(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
