#!/usr/bin/env python3
"""Check whether the five listed SEFSC Gulf audio metadata releases cover survey cruises."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import json, sys

RECORDS = {
    'EF': '26aca3e5ddfa95fd3cb576637d43d3713b201d54a97fed111d91991a97390f2e',
    'EI': '54105657671aaf8207912b56c5e74025734a9669458cb351326978e21f90a2fd',
    'EP': '193765ba06163a922be3a9c0b7f87d027e9a6954a74891f492df5dad9192eaad',
    'GI': 'ed96f80b0dd4f03edb451571e01e63b1a03b250e72b09c810c04a400c109444b',
    'WF': '78f6628cf69a301cd0201e3b946da08cf8d5f66569922d5b2527c885b907f31d',
}
CRUISES = [('2012-06-07','2012-08-06'),('2014-07-02','2014-07-31')]


def main(root):
    n = 0
    for code, expected in RECORDS.items():
        data = (root / f'SEFSC_GOMx_{code}_01.json').read_bytes()
        assert sha256(data).hexdigest() == expected
        info = json.loads(data)
        dep = info['DEPLOYMENT']
        a, b = [datetime.fromisoformat(dep[x]).date() for x in ('AUDIO_START','AUDIO_END')]
        overlap = any(a <= datetime.fromisoformat(e).date() and b >= datetime.fromisoformat(s).date() for s,e in CRUISES)
        n += overlap
        print(code, str(a), str(b), dep['DEPLOY_TYPE'], len(info['CHANNELS']), 'cruise overlap', overlap)
    print('metadata releases',len(RECORDS),'cruise date overlap',n)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
