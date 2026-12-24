"""Recount via fractional days and sample counts, starting at each B interval."""
import io
import sys
import zipfile
from statistics import mean

import openpyxl

with zipfile.ZipFile(sys.argv[1]) as z:
    books = [openpyxl.load_workbook(io.BytesIO(z.read(f'BUOY {i} DATA.xlsx')), data_only=True)
             for i in [3, 4]]
a = [(r[7], r[9]) for r in list(books[0].active.values)[7:]]
b = sorted((r[13], r[5]) for r in list(books[1].active.values)[10:])
times = [t for t, _ in a]
a = sorted((t, x) for t, x in a if times.count(t) == 1)
errors = {}
for (start, last), (end, target) in zip(b, b[1:]):
    if int(end) != int(start) or end < 185:
        continue
    for t, x in a:
        if start < t and (t-start)*86400 <= 3600 and 2 < (end-t)*86400 <= 120:
            errors.setdefault(int(t), []).append([abs(target-v)/192 for v in (last, x)])
            break
print(sum(map(len, errors.values())), len(errors))
for index in (0, 1):
    print(mean(mean(pair[index] for pair in day) for day in errors.values()))
