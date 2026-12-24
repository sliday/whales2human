"""Standard-library replication of the #1802 primary tests from #1754 CSVs."""
from collections import Counter
import csv
from itertools import combinations
import math
from pathlib import Path
from statistics import median, mean
import sys


def load(folder, table):
    with (folder / ('id-pooledlag-' + table + '.csv')).open() as f:
        for r in csv.DictReader(f):
            def center(prefix,start):
                a = [float(r[prefix+str(i)]) for i in range(start,start+30)]
                m = mean(a)
                z = [v-m for v in a]
                norm = math.sqrt(math.fsum(v*v for v in z)) or 1
                return [v/norm for v in z]
            yield r['label'],r.get('day',r.get('channel')),float(r['x39']),center('x',9),center('c',0)


def distance(a,b):
    return math.log1p(abs(a[2]-b[2])) + sum(
        1-math.fsum(u*v for u,v in zip(a[i],b[i])) for i in (3,4))


def check(folder):
    first = '2005-01-23'
    clips = list(load(folder,'features'))
    absent = list(load(folder,'absent'))
    early = [a for a in clips if a[1]==first]
    labels = sorted({a[0] for a in early})
    assert len(labels)==4 and len(clips)==231 and len(absent)==26
    tests = [a for a in clips if a[1]>first]+absent
    print('method labels references n_cal n_known correct wrong n_return return_issues 5130 ch1 ch2')
    for method in ('sum','lag'):
        averages = []
        for pair in combinations(labels,2):
            gallery = [[x for x in early if x[0]==k] for k in pair]

            def cost(z):
                if method=='sum':
                    return [median(distance(z,e) for e in group) for group in gallery]
                return [abs(z[2]-median(e[2] for e in group)) for group in gallery]

            cal = [min(cost(x)) for x in early if x[0] not in pair]
            total,issued = Counter(), Counter()
            for row in tests:
                if row[1] in ('1','2'):
                    group = 'ch'+row[1]
                elif row[0]=='5130':
                    group = '5130'
                elif row[0] in pair:
                    group = 'enrolled'
                else:
                    group = 'return'
                total[group] += 1
                a,b = cost(row)
                rank = 1+sum(v<=min(a,b) for v in cal)
                if a==b or 10*rank>len(cal)+1:
                    continue
                if group=='enrolled':
                    issued['correct' if row[0]==pair[int(b<a)] else 'wrong'] += 1
                else:
                    issued[group] += 1
            assert (total['5130'],total['ch1'],total['ch2'])==(16,13,13)
            c,w = issued['correct'],issued['wrong']
            print(method,'/'.join(pair),'/'.join(str(len(v)) for v in gallery),
                  len(cal),total['enrolled'],c,w,total['return'],issued['return'],
                  issued['5130'],issued['ch1'],issued['ch2'])
            averages.append([c/total['enrolled'],c/(c+w) if c+w else math.nan,
                             issued['return']/total['return'],issued['5130']/16,
                             issued['ch1']/13,issued['ch2']/13])
        print(method,'equal-pair recall precision return 5130 ch1 ch2',
              *[round(mean(col),8) for col in zip(*averages)])


if __name__ == '__main__':
    check(Path(sys.argv[1]))
