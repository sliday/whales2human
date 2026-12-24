"""After review: the axis along which each whale swam, by the compass of the file. Usage: headings.py DIR

If a file were mirrored in both sensors, east and west would change places. Then a whale in Haro Strait, which runs north-northwest,
would seem to swim along the other diagonal. Axes are magnetic, true ones are about 17 degrees more. SOUTH marks the Southern Residents.
"""
import sys,glob,re,numpy as np
SR=('10_261m','10_264m','10_265m','14_263m','14_264m')
for f in sorted(glob.glob(sys.argv[1]+'/oo*.npz')):
    t=re.search(r'oo(\d\d_\d+[a-z])',f)[1]; m=np.load(f); a,b=m['Aw'].astype(float),m['Mw'].astype(float); p,r,q=m['p'],m['roll'],m['pitch']
    u=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9); n=b-(b*u).sum(1,keepdims=True)*u
    # left-handed frame (forward,right,up): horizontal component of nose along magnetic north and east. east = right-hand of north seen from above
    # right axis R=(0,1,0), forward F=(1,0,0). heading clockwise from north: atan2(E.F, N.F); use level body: N.F and N.R (R is 90 deg clockwise of F) -> heading = atan2(-N.R, N.F)
    k=(np.abs(r)<np.radians(40))&(np.abs(q)<np.radians(40))
    h=np.arctan2(-n[k,1],n[k,0]); hf=m['head'][k]; d=np.degrees(np.angle(np.exp(1j*(hf-h))))
    z=np.exp(2j*h).mean(); ax=(np.degrees(np.angle(z))/2)%180; H=np.histogram(np.degrees(h)%360,np.arange(0,361,45))[0]/k.sum()
    print(t,'SOUTH' if t in SR else 'north',f'axis {ax:.0f}/{ax+180:.0f} strength {abs(z):.2f}; share by octant from N clockwise',np.round(100*H).astype(int),f'file heading minus magnetic {np.median(d):+.0f} (spread {np.subtract(*np.quantile(d,[.75,.25])):.0f})')
