"""Make station_rows.csv from the NOAA survey file. Same columns, order and bytes as `spread.py extract` of T-2624.

curl -s "https://storage.googleapis.com/nmfs_odp_afsc/ABL/Longline%20Sablefish%20Survey_ID_17218.csv" | python3 -I extract.py station_rows.csv

Reads 853 MB from stdin and stores one row for each different station record, with the number of equal rows. Standard library only.
"""
import collections, csv, hashlib, io, sys

SOURCE = 'a2176be24efed57c6b3e8aa9e8ea354216a71e27e839c578a40ce6227369725a'
TABLE = 'bcf5d1b9a4cb2b27f807423692d2444f2d2d8a4559322e83bd6f24409dda8083'
KEEP = ('cruise_number vessel_number station_number country year haul_date station_type council_sablefish_management_area '
        'geographic_area_name depredation_flag haul rpn_filter mammal_sighting location_1').split()


class Tap(io.RawIOBase):
    """stdin that is hashed while it is read"""
    sha = hashlib.sha256()
    def readable(self): return True
    def readinto(self, b):
        d = sys.stdin.buffer.read(len(b)); b[:len(d)] = d; self.sha.update(d); return len(d)


rd = csv.reader(io.TextIOWrapper(io.BufferedReader(Tap(), 1 << 20), encoding='utf-8', newline=''))
head = next(rd); ix = [head.index(k) for k in KEEP]
rows = collections.Counter(tuple(r[i] for i in ix) for r in rd)
with open(sys.argv[1], 'w', newline='') as f:
    w = csv.writer(f); w.writerow(KEEP + ['rows'])
    for k in sorted(rows): w.writerow(k + (rows[k],))
print('source', 'as in plan.md' if Tap.sha.hexdigest() == SOURCE else 'DIFFERS: ' + Tap.sha.hexdigest())
made = hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest()
print('table ', 'as in plan.md' if made == TABLE else 'DIFFERS: ' + made)
