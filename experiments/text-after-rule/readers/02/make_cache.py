"""Read clall.txt once, keep the clicks of the Dominica 2014-2016 tags, cache them as npz."""
import sys,collections,numpy as np,os
src=sys.argv[1]; out=sys.argv[2]
keep=collections.defaultdict(list); counts=collections.Counter()
with open(src) as f:
    next(f)
    for line in f:
        a=line.split()
        t=a[2].strip('"'); counts[t]+=1
        if t[:4] in ('sw14','sw15','sw16'):
            keep[t].append((float(a[1]) if a[1]!='NA' else np.nan,float(a[3]) if a[3]!='NA' else np.nan))
np.savez(out,**{k:np.array(v) for k,v in keep.items()})
for t in sorted(counts):
    print(t,counts[t],end='; ')
print()
for t in sorted(keep):
    v=np.array(keep[t]); print(t,len(v),'t %.1f-%.1f'%(np.nanmin(v[:,0]),np.nanmax(v[:,0])),'nan',np.isnan(v).sum(0),'sorted',bool((np.diff(v[:,0])>=0).all()),'dups',len(v)-len(np.unique(v[:,0])),'zmax %.0f'%np.nanmax(v[:,1]))
