"""Reconstruct local and shared-clock anchor positions and exact window classes."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
import io
import json
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_joint import recordings, exact_links, export

root = Path(sys.argv[1])
with redirect_stdout(io.StringIO()) as buffer:
    export(root)
info = {int(k):v for k,v in json.loads(buffer.getvalue()).items()}
audio = recordings(root)
adj = defaultdict(list)
for i,j,delta in exact_links(audio):
    adj[i].append((j,delta))
    adj[j].append((i,-delta))

clock = {}
for root_id in audio:
    if root_id in clock:
        continue
    stack = [(root_id,0)]
    while stack:
        i,t = stack.pop()
        if i in clock:
            assert clock[i]==(root_id,t)
            continue
        clock[i] = root_id,t
        stack.extend((j,t+d) for j,d in adj[i])

identities = {}
with (here/'id-sharedmarks-anchors.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','mark','local','component','offset','window','variable'])
    for i in sorted(info):
        component,offset = clock[i]
        for j,k in enumerate(info[i][3],1):
            segment = audio[i][k-88:k+353]
            assert len(segment)==441
            key = segment.astype('<i2').tobytes()
            uid = identities.setdefault(key,len(identities)+1)
            out.writerow([i,j,k,component,offset,uid,int(np.ptp(segment)>0)])
