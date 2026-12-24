#!/usr/bin/env python3
"""Count paths, not biological outcomes, in the pinned AVATARS Git tree."""
from collections import Counter
from pathlib import Path
import json, sys
ROOT = 'd57146125560941802ca8684df3a4af91b2ce1a6'


def main(path):
    tree = json.loads(path.read_text())
    assert tree['sha'] == ROOT and tree['truncated'] is False
    groups = ['Engg_whale_postprocessed_trace', 'Feb24_Dominica_Data', 'dswp_parsed_data_moving_sensors']
    for group in groups:
        prefix = f'Autonomy_module/{group}/'
        stems = [r['path'][len(prefix):-len('acoustic_end_start.csv')]
                 for r in tree['tree'] if r['type'] == 'blob' and r['path'].startswith(prefix)
                 and r['path'].endswith('acoustic_end_start.csv')]
        if group == 'Feb24_Dominica_Data':
            dates = stems
        else:
            dates = [s.rsplit('_', 1)[0] for s in stems]
        print(group, 'files',len(stems),'dates',len(set(dates)), 'multiple file dates', sorted((d, n) for d,n in Counter(dates).items() if n > 1))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
