"""Separate radius changes from score changes using the primary panels."""
from collections import Counter
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_rejectpair import names,panel,display,here

with (here/'id-rejectpair-decisions.csv').open() as f:
    primary = {(r['panel'],r['omit'],r['channel'],r['clip']):r for r in csv.DictReader(f)}

print('panel rule group masked(n issued kept control) known(n issued kept control)',
      'correct(issued kept control) unseen(n issued kept control)')
for clean in (False,True):
    p = 'clean' if clean else 'all'
    variants = {}
    for mode in ('joint','scores','radius'):
        variants[mode] = {(r['omit'],r['channel'],r['clip']):r for k in ('none',*names)
                          for r in panel(clean,k,mode)}
        for group in ('known','masked','5130','ch1','ch2'):
            subset = [r for (k,ch,i),r in variants[mode].items()
                      if (group=='known' and k=='none' and r['label'] in names)
                      or (group=='masked' and k==r['label'])
                      or (group=='5130' and k=='none' and r['label']=='5130')
                      or (group=='ch'+ch and k=='none')]
            print(p,mode,group,end=' ')
            display(subset)
    counts = Counter()
    for key,r in variants['joint'].items():
        assert int(primary[(p,*key)]['kept'])==r['kept']
        if not r['issued'] or r['kept']:
            continue
        if r['omit']==r['label']:
            group = 'masked'
        elif r['omit']=='none' and r['label'] in names:
            group = 'known'
        else:
            continue
        scores,radius = [not variants[k][key]['kept'] for k in ('scores','radius')]
        counts[group,'both' if scores and radius else 'scores' if scores else 'radius' if radius else 'neither']+=1
    print(p,'blocked by joint',sorted(counts.items()))
