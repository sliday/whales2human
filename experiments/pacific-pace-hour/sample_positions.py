"""Where the measured pieces of the files in sha256-sample.csv lie in the sound, and the interval measured once more from the archive.

    python3 -I sample_positions.py        from this folder; reads some 20 MB, keeps nothing; numpy, scipy and ffmpeg

The column `second` of pieces.csv is time by the recorder's clock since the file began. The recorder pauses, and a file holds only the
sound between pauses, so that is not the place in the file. `first_sample` here is: the first of up to 200,000 samples (20 s at 10,000
a second), counted from 0 at the start of the decoded file. The interval is measured again with sound.py, unchanged."""
import csv
import datetime as dt
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sound as S  # noqa: E402

rows = [r for r in csv.DictReader(open(HERE / "pieces.csv")) if r["pace"]]
same = n = 0
with open(HERE / "sample-positions.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file", "second_by_clock", "first_sample", "interval_in_pieces_csv", "clicks_in_pieces_csv", "interval_again", "clicks_again"])
    for a in csv.DictReader(open(HERE / "sha256-sample.csv")):
        h = S.head(a["name"])
        t0 = h["blocks"][0][1]
        for r in sorted((r for r in rows if r["file"] == a["name"].rsplit("/", 1)[1]), key=lambda r: float(r["second"])):
            at = t0 + dt.timedelta(seconds=float(r["second"]))
            pos, s, _ = [b for b in h["blocks"] if b[1] <= at + dt.timedelta(seconds=.1)][-1]
            want = pos + (at - s).total_seconds() * S.SR
            i = min(range(int(want // (10 * S.SR)) - 1, int(want // (10 * S.SR)) + 3), key=lambda k: abs(S.step(k) - want))
            assert abs(S.step(i) - want) <= .06 * S.SR, (r["file"], r["second"])
            q = S.get(h["name"], h["seek"] + 18 * i, h["seek"] + 18 * (i + 3))
            p = [struct.unpack(">QQH", q[18 * m:18 * m + 18])[:2] for m in range(3)]
            assert [v[0] for v in p] == [S.step(i + m) for m in range(3)]
            x = S.decode(h, S.get(h["name"], p[0][1] + h["start"], p[2][1] + h["start"]))[:20 * S.SR]
            best = S.pace(x)[0]
            again = (f"{best[0]:.4f}", str(best[1])) if best else ("", "")
            n += 1
            same += again == (r["pace"], r["clicks"])
            w.writerow([r["file"], r["second"], S.step(i), r["pace"], r["clicks"], *again])
print(f"{n} pieces of {len(list(csv.DictReader(open(HERE / 'sha256-sample.csv'))))} files; interval and clicks the same again in {same}")
