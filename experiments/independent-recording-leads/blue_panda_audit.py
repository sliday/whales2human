#!/usr/bin/env python3
"""Exploratory coverage recount from pinned reports and a map, not whale outcomes."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime

INPUTS = {
    'blue2024.pdf': '7caa2b1979d160b093e6bb96a7943d5117eb62036bb04362bce9de541820f25e',
    'blue2025.pdf': 'fd07c914c49f495e6cb97c87402b167bf889d6edcdeb66de39ad46bc347fb842',
    'blue2026-paper.pdf': '14420bbadfff8ab63a310aa2844b94d76efac6bf63a85edf920422ad65b1b91d',
    'map.html': '7d720c55cb9b00694089b5e6c8d230c27a942bc501367e0671670c827c580602',
}
TREE = 'e36d131f900a4bc74c54ac8b079b8b2ab58e66da'
HTML_BLOB = 'a8b10abc01fc97cb471144564707d5f66d55549c'

def seconds(s):
    h, m, s = map(int, s.split(':'))
    return h * 3600 + m * 60 + s

def clock(n):
    return f'{n//3600:02}:{n//60%60:02}:{n%60:02}'

def check(cond, msg):
    if not cond:
        raise ValueError(msg)

def main(directory):
    for name, expected in INPUTS.items():
        check(hashlib.sha256((directory/name).read_bytes()).hexdigest() == expected, 'changed input: '+name)
    def pdf(name):
        return subprocess.check_output(['pdftotext', '-layout', str(directory/name), '-'], text=True)
    report = pdf('blue2024.pdf')
    # The table headings delimit the two tables, avoiding duplicate later dates.
    sight = report.split('Table 2. Summary detail of recorded cetacean sightings')[-1].split('4.2 Sperm whales’ acoustic recordings')[0]
    sound = report.split('Table 3. Summary details of the acoustic recordings')[-1].split('During the sightings of single adult males')[0]
    t2 = {}
    for date, start, end, dur, size in re.findall(r'^\s*(2024-\d\d-\d\d)\s+Sperm whale\s+(\d\d:\d\d:\d\d)\s+(\d\d:\d\d:\d\d)\s+(\d\d:\d\d:\d\d)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*$', sight, re.M):
        check(date not in t2, 'duplicate sighting date')
        check(seconds(end) - seconds(start) == seconds(dur), 'inconsistent sighting duration')
        t2[date] = (int(size), seconds(dur))
    t3 = {}
    for date, size, count, gb, dur, labels in re.findall(r'^\s*(\d\d/\d\d/2024)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+(\d\d:\d\d:\d\d)\s+([A-Z, ]+)\s*$', sound, re.M):
        date = datetime.strptime(date, '%d/%m/%Y').date().isoformat()
        check(date not in t3, 'duplicate acoustic date')
        t3[date] = (int(size), int(count), seconds(dur), set(labels.replace(' ', '').split(',')))
    check(len(t2) == len(t3) == 4 and t2.keys() == t3.keys(), 'expected four matched sighting/recording date rows')
    print('date group_size audio_files audio_sum sighting_span coda_label')
    for d in sorted(t2):
        size, n, duration, labels = t3[d]
        check(size == t2[d][0], 'group-size mismatch')
        print(d, size, n, clock(duration), clock(t2[d][1]), int('CD' in labels))
    for name, keys in [('group', [d for d in t3 if t3[d][0] > 1]), ('solitary', [d for d in t3 if t3[d][0] == 1]), ('all', list(t3))]:
        print(name, 'dates', len(keys), 'files', sum(t3[d][1] for d in keys), 'audio_sum', clock(sum(t3[d][2] for d in keys)), 'sighting_span_sum', clock(sum(t2[d][1] for d in keys)))
    later = ' '.join(pdf('blue2025.pdf').split())
    check('Sperm whales were only acoustically detected and tracked once' in later and 'never located at the surface the next morning' in later, '2025 coverage wording changed')
    print('2025: one reported acoustic track, zero visual sperm-whale encounters')
    paper = ' '.join(pdf('blue2026-paper.pdf').split())
    check('A total of 1,725 location messages were received, providing 57 days of movement data' in paper and 'On 27 July 2024, one solitary adult male sperm whale' in paper, 'paper coverage wording changed')
    print('2026 paper: 1 tagged solitary male, 1725 location messages, 57 days; same July 27 encounter')
    tree = json.loads((directory/'tree.json').read_text())
    check(tree.get('sha') == TREE and tree.get('truncated') is False, 'wrong or incomplete tree')
    blobs = [r for r in tree['tree'] if r['type'] == 'blob']
    media = [r for r in blobs if Path(r['path']).suffix.lower() in {'.wav','.flac','.mp3','.aac','.aif','.aiff','.ogg','.opus','.wma','.m4a','.mp4','.mov','.avi','.mkv','.webm','.m4v','.mts','.m2ts'}]
    html = (directory/'map.html').read_bytes()
    blob_hash = hashlib.sha1(f"blob {len(html)}".encode() + bytes([0]) + html).hexdigest()
    entry = [r for r in blobs if r['path'] == 'index.html']
    check(len(entry) == 1 and entry[0]['sha'] == HTML_BLOB and blob_hash == HTML_BLOB, 'map tree/blob mismatch')
    print('map tree blobs', len(blobs), 'common audio/video suffix files', len(media), 'html bytes', len(html), 'blob verified', blob_hash == HTML_BLOB)
    lower = html.lower()
    print('map layer literal counts', *(lower.count(x.lower()) for x in [b'Sperm Whale Track', b'Sperm Whale Positions by Date', b'Sperm Whale Positions by Movement Persistence']))
    print('map HTML media markers', *(lower.count(x) for x in [b'<audio', b'<video', b'.wav', b'.flac', b'.mp4', b'.mov']))
    print('Eligibility: 0 verified caller-to-recipient movement groups; no biological outcome scored.')

if __name__ == '__main__':
    main(Path(sys.argv[1]))
