#!/usr/bin/env python3
"""Read the times of killer whale calls (and, for Quinault Canyon, of sperm whale clicks)
off the day-by-hour drawings in the public Scripps reports. Needs numpy, scipy, pillow, pdfimages.

  python3 -I read_plots.py GOA_REPORTS NWTRC_REPORTS WORK

WORK/quinault_names.txt must hold the public list of Quinault sound files of DCLDE 2027 (killer whale calls, same
recorder; the command is in experiments/README.md). Their start times are read from the names and are not copied here.
Writes WORK/bars.csv (site, kind, start, end), WORK/quinault_sperm.csv (hour, share) and prints
how the reading compares with the exact times printed on the call pictures of Rice et al.
"""
import csv, datetime as dt, os, re, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

D = dt.date
H = dt.timedelta(hours=1)
# the drawings are 0.35% longer than their own date labels (found on every report, see plan)
SCALE = 1.0037
# x of 0 h, x of 24 h, row of day 0, rows per day (down positive), day 0, first and last day read
AXES = {
    'g538': (84.0, 452.2, 11 + 2.9386 * .3, 2.9386, D(2011, 7, 13), D(2011, 7, 13), D(2012, 2, 18)),
    'g546c': (86.0, 453.5, 9 - 1.5922 * .4, 1.5922, D(2012, 5, 1), D(2012, 5, 3), D(2013, 2, 20)),
    'g546p': (86.0, 453.5, 9 - 1.5922 * .4, 1.5922, D(2012, 5, 1), D(2012, 9, 9), D(2013, 6, 10)),
    'g551c': (63.0, 331.7, 14.6 - 1.4516 * .82, 1.4516, D(2013, 6, 6), D(2013, 6, 6), D(2014, 4, 28)),
    'g551p': (63.0, 331.7, 14.6 - 1.4516 * .82, 1.4516, D(2013, 6, 6), D(2013, 6, 11), D(2014, 3, 20)),
    'g551q': (63.0, 331.7, 14.6 - 1.4516 * .82, 1.4516, D(2013, 6, 6), D(2013, 6, 10), D(2014, 4, 15)),
    'g646c': (138.0, 723.7, 52 - 1.3771 * 1.4, 1.3771, D(2017, 9, 1), D(2017, 9, 14), D(2019, 9, 26)),
    'g646k': (877.0, 1462.7, 52 - 1.3771 * 1.9, 1.3771, D(2017, 9, 1), D(2019, 4, 25), D(2019, 9, 26)),
    # Quinault Canyon: the row of day 0 is found from the ticks of each drawing, then moved by SHIFT days
    'q535': (85.9, 451.7, None, (655 - 13) / 280 * -SCALE, D(2011, 1, 27), D(2011, 1, 28), D(2011, 10, 6)),
    'q542': (86.0, 453.3, None, 638 / 203 * SCALE, D(2011, 12, 7), D(2011, 12, 8), D(2012, 6, 29)),
    'q550': (63.0, 331.4, None, 472 / 287 * SCALE, D(2012, 9, 14), D(2012, 9, 15), D(2013, 6, 27)),
}
SHIFT = {'q535': .10, 'q542': 0., 'q550': 0.}
# report, page, picture on the page, axes, site, kind ('call' defines visits, 'click' only spoils controls)
KW = [('MPLTM538-2012', 38, 3, 'g538', 'CB', 'call'),
      ('MPLTM546-2013', 60, 1, 'g546c', 'CB', 'call'), ('MPLTM546-2013', 59, 1, 'g546c', 'CB', 'click'),
      ('MPLTM546-2013', 60, 2, 'g546p', 'PT', 'call'), ('MPLTM546-2013', 59, 2, 'g546p', 'PT', 'click'),
      ('MPLTM551-2014', 76, 1, 'g551c', 'CB', 'call'), ('MPLTM551-2014', 70, 1, 'g551c', 'CB', 'click'),
      ('MPLTM551-2014', 76, 3, 'g551p', 'PT', 'call'), ('MPLTM551-2014', 74, 2, 'g551p', 'PT', 'call'),
      ('MPLTM551-2014', 70, 3, 'g551p', 'PT', 'click'),
      ('MPLTM551-2014', 76, 4, 'g551q', 'QN', 'call'), ('MPLTM551-2014', 70, 4, 'g551q', 'QN', 'click'),
      ('MPLTM646-2020', 39, 0, 'g646c', 'CB', 'call'), ('MPLTM646-2020', 39, 0, 'g646k', 'KOA', 'call'),
      ('MPLTM535-2012', 47, 0, 'q535', 'QC', 'call'), ('MPLTM535-2012', 47, 2, 'q535', 'QC', 'click'),
      ('MPLTM542-2013', 49, 1, 'q542', 'QC', 'call'), ('MPLTM542-2013', 49, 3, 'q542', 'QC', 'click'),
      ('MPLTM550-2014', 52, 0, 'q550', 'QC', 'call'), ('MPLTM550-2014', 51, 0, 'q550', 'QC', 'click'),
      ('MPLTM550-2014', 51, 1, 'q550', 'QC', 'click')]
SPERM = [('MPLTM535-2012', 48, 0, 'q535'), ('MPLTM542-2013', 50, 1, 'q542'), ('MPLTM550-2014', 53, 1, 'q550')]
# exact UTC times printed on the call pictures of Rice et al. 2023 (first example of each encounter)
PICTURES = '''CB 07/22/2011 09:54|CB 08/01/2011 06:23|CB 05/18/2012 00:21|CB 06/04/2012 18:52|CB 07/06/2012 21:26
CB 08/01/2012 02:12|CB 10/11/2012 07:30|CB 06/09/2013 14:50|CB 06/26/2013 07:22|CB 07/05/2013 14:40|CB 07/18/2013 20:30
CB 08/06/2013 06:22|CB 10/12/2013 02:04|CB 05/13/2014 20:45|CB 06/14/2015 07:43|CB 06/15/2017 00:51|CB 07/12/2019 08:50
CB 09/07/2019 23:27|KOA 07/17/2019 15:57|KOA 09/04/2019 19:29|KOA 09/11/2019 08:43|PT 10/02/2012 03:25|PT 11/13/2013 16:29
PT 11/18/2013 18:08|PT 06/11/2014 09:45|PT 06/24/2014 14:07|PT 07/02/2014 07:31|PT 07/26/2014 16:09|PT 08/21/2014 21:05
QN 07/21/2013 18:45|QN 07/22/2013 04:14|QN 09/05/2013 15:50|QN 11/26/2014 01:30|QN 05/26/2015 05:38|QN 05/05/2017 09:03
QN 05/06/2017 01:18|QN 05/09/2017 19:20|QN 05/15/2017 18:16|QN 06/16/2017 03:56|QN 06/17/2017 00:22|QN 06/17/2017 01:27
QN 06/17/2017 14:14|QN 07/01/2017 10:38|AB 05/04/2017 20:27|AB 08/06/2017 21:31|AB 08/25/2017 17:32'''




def pictures(work):
    """exact times: the pictures above, and the names of the Quinault sound files in the reader's own list"""
    o = []
    for x in PICTURES.replace('\n', '|').split('|'):
        s, d, t = x.split()
        o.append((s, dt.datetime.strptime(d + ' ' + t, '%m/%d/%Y %H:%M')))
    for x in sorted(re.findall(r'QC_(\d{6}_\d{4})\d\d_', open(os.path.join(work, 'quinault_names.txt')).read())):
        o.append(('QC', dt.datetime.strptime(x, '%y%m%d_%H%M')))
    return o


def load(work, folders, rep, page, n):
    root = os.path.join(work, f'{rep}_p{page}')
    if not os.path.exists(f'{root}-000.png'):
        pdf = next(p for p in (os.path.join(f, rep + '.pdf') for f in folders) if os.path.exists(p))
        subprocess.run(['pdfimages', '-png', '-f', str(page), '-l', str(page), pdf, root], check=True)
    return np.asarray(Image.open(f'{root}-{n:03d}.png').convert('RGB')).astype(float)


def tick0(a, key):
    """row of the tick of day 0 on a Quinault drawing"""
    g = a.sum(2); bl = a[..., 2] - np.maximum(a[..., 0], a[..., 1])
    x0 = int(round(AXES[key][0]))
    t = ((g < 480) & (bl < 30))[:, x0 - 5:x0 - 1].mean(1) > .6
    rows = np.where(t)[0]
    return rows[-1] if key == 'q535' else rows[0]


def bars(a, key):
    """list of (row of centre, first px, last px) of blue bars, and the axes with the row of day 0 filled in"""
    x0, x24, y0, s, d0, da, db = AXES[key]
    if y0 is None: y0 = float(tick0(a, key))
    ra, rb = sorted((y0 + s * (da - d0).days, y0 + s * (db - d0).days))
    X0, X1 = int(round(x0)) + 1, int(round(x24)); Y0 = max(0, int(ra) - 1); Y1 = min(a.shape[0], int(rb) + 3)
    q = a[Y0:Y1, X0:X1]; R = q[..., 0]; bl = q[..., 2] - np.maximum(R, q[..., 1])
    drop = np.clip(nd.median_filter(R, size=(9, 1)) - R, 0, None)
    m = (bl >= 14) & (drop >= 50); solid = m.copy()
    if key.startswith('g646'):
        m = nd.binary_opening(m, np.ones((1, 5)))
    else:
        m = nd.binary_closing(np.pad(m, 3), np.ones((1, 5)))[3:-3, 3:-3]
        m = nd.binary_opening(m, np.ones((1, 2)))
    lab, _ = nd.label(m, np.ones((3, 3))); out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        reg = lab[sl] == i; w = drop[sl] * reg
        if w.sum() < 150: continue
        # a dotted line of the grid is filled for half of its length only
        if reg.shape[1] >= 8 and (solid[sl] & reg).any(0).mean() < .75: continue
        yc = (w.sum(1) * (np.arange(w.shape[0]) + sl[0].start + Y0)).sum() / w.sum()
        out.append((yc, sl[1].start + X0, sl[1].stop + X0))
    return out, (x0, x24, y0, s, d0, da, db)


def main(goa, nw, work):
    os.makedirs(work, exist_ok=True); rows = []
    for rep, page, n, key, site, kind in KW:
        o, (x0, x24, y0, s, d0, da, db) = bars(load(work, (goa, nw), rep, page, n), key)
        d = np.array([(b[0] - y0) / s for b in o])
        d = d - SHIFT.get(key, 0.); k = np.round(d).astype(int) if len(d) else d
        print(f'{rep} p{page} {site:3s} {kind:5s} bars {len(o):3d}  distance from the middle of a day: sd '
              f'{(d - k).std() if len(d) else 0:.2f}')
        for (yc, a, b), kk in zip(o, k):
            day = dt.datetime.combine(d0, dt.time()) + dt.timedelta(int(kk)); pp = (x24 - x0) / 24
            rows.append((site, kind, day + max(0, (a - x0) / pp) * H, day + min(24, (b - x0) / pp) * H))
    hit = miss = 0; extra = []; cover = {}
    for rep, page, n, key, site, kind in KW:
        if kind == 'call': cover.setdefault(site, []).append(AXES[key][5:7])
    for s, t in pictures(work):
        near = [r for r in rows if r[0] == s and r[1] == 'call' and r[2] - .6 * H <= t <= r[3] + .6 * H]
        drawn = any(a <= t.date() <= b for a, b in cover.get(s, []))
        if near: hit += 1
        else:
            miss += drawn; extra.append((s, 'exact', t, t + H / 12))
    print(f'exact times from pictures and file names: {hit} fall on a bar of the same day and hour, {miss} lie in a drawn period '
          f'without a bar, {len(extra) - miss} in periods without a drawing')
    rows += extra
    with open(os.path.join(work, 'bars.csv'), 'w') as f:
        w = csv.writer(f)
        for r in sorted(rows): w.writerow((r[0], r[1], r[2].strftime('%Y-%m-%d %H:%M'), r[3].strftime('%Y-%m-%d %H:%M')))
    with open(os.path.join(work, 'quinault_sperm.csv'), 'w') as f:
        w = csv.writer(f)
        for rep, page, n, key in SPERM:
            a = load(work, (goa, nw), rep, page, n); x0, x24, y0, s, d0, da, db = AXES[key]; y0 = float(tick0(a, key))
            R = a[..., 0]; m = (a[..., 2] - np.maximum(R, a[..., 1]) >= 14) & (R < 130); pp = (x24 - x0) / 24
            for i in range((da - d0).days, (db - d0).days + 1):
                y = int(round(y0 + s * (i + SHIFT[key])))
                for h in range(24):
                    v = m[y, int(round(x0 + h * pp)) + 1:int(round(x0 + (h + 1) * pp))].mean()
                    w.writerow(((dt.datetime.combine(d0, dt.time(h)) + dt.timedelta(i)).strftime('%Y-%m-%d %H:%M'), f'{v:.3f}'))


if __name__ == '__main__':
    main(*sys.argv[1:4])
