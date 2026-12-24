"""Could a tilt of the axes or the edges of a spell make the turn toward the belly? Usage: turn_attack.py DIR"""
import glob,sys,numpy as np,scipy.signal as sg
S=sys.argv[1]+'/'
def run(tilt=0,roll0=0,edge=0,deep=30,band=(45,135)):
    o={'right':[], 'left':[]}
    for f in sorted(glob.glob(S+'oo*.npz')):
        if '11_224b' in f: continue
        m=np.load(f); a,b=(sg.sosfiltfilt(sg.butter(2,.2,fs=5,output='sos'),np.nan_to_num(m[k].astype(float)),axis=0) for k in('Aw','Mw')); z=m['p'].astype(float)
        c,s=np.cos(np.radians(tilt)),np.sin(np.radians(tilt)); P=np.array([[c,0,s],[0,1,0],[-s,0,c]]); c,s=np.cos(np.radians(roll0)),np.sin(np.radians(roll0)); Q=np.array([[1,0,0],[0,c,s],[0,-s,c]]); a,b=a@P@Q,b@P@Q
        u=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9); n=b-(b*u).sum(1,keepdims=True)*u; w=np.degrees(np.gradient(np.unwrap(np.arctan2(n[:,2]*u[:,1]-n[:,1]*u[:,2],n[:,0]))))*5
        r=np.degrees(np.arctan2(u[:,1],u[:,2])); q=np.degrees(np.arcsin(np.clip(u[:,0],-1,1))); ok=(z>deep)&(np.abs(q)<50)&(np.abs(w)<60)
        for name,sgn in(('right',-1),('left',1)):
            k=ok&(sgn*r>band[0])&(sgn*r<band[1])
            if edge: k=np.convolve(k,np.ones(2*edge*5+1),'same')>=2*edge*5+1
            if k.sum()>=150: o[name].append(w[k].mean())
    return '  '.join(f"{n} {np.mean(v):+.1f} ({sum(x>0 for x in v)} of {len(v)} to the right)" for n,v in o.items())
for word,kw in (('as is',{}),('body axis pitched +15',{'tilt':15}),('body axis pitched -15',{'tilt':-15}),('roll zero +15',{'roll0':15}),('roll zero -15',{'roll0':-15}),('3 s from the edge of a spell',{'edge':3}),('below 100 m',{'deep':100}),('roll 70 to 110',{'band':(70,110)})): print(word+':',run(**kw),flush=True)
