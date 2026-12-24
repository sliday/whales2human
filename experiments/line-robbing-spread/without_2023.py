"""The main test without 2023, the one year whose report NOAA's library does not give to programs.

    python3 -I without_2023.py S1.docx station_rows.csv REPORT_DIR

After the score. @DenisSergeevitch found in review that this year decides the verdict. Functions of spread.py, unchanged; its measure
takes the years present, so the mean of 2011-2022 is used. 20,000 shuffles."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spread as S  # noqa: E402

pos, _, present, flag, _ = S.load(sys.argv[1:4])
M, R = S.Map(pos), random.Random(2624)
H = [sorted(flag[y] & present[y] & set(S.GULF)) for y in S.YEARS]
for name, h in (("all years", H), ("without 2023", H[:-1])):
    stat = lambda x: S.later_minus_early(S.yearly(M, x))
    null, tried = S.shuffled(M, h, R, stat, need=20000, cap=2000000)
    print(f"{name}: {sum(map(len, h[1:]))} hits after 1998, {stat(h):.0f} km, p = {S.p_of(stat(h), null):.4f} ({len(null)} shuffles kept)")
