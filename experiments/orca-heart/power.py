"""How large must a push be to be found? As --planted in score.py, larger pushes. Usage: power.py DIR 4,6 SEED"""
import importlib.util,sys,pathlib,numpy as np
sp=importlib.util.spec_from_file_location('s',pathlib.Path(__file__).with_name('score.py')); s=importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
mgs=[float(x) for x in sys.argv[2].split(',')]; s.rng=np.random.default_rng(int(sys.argv[3]))
on={t:[(w[4],w[5]) for w in s.windows(pathlib.Path(sys.argv[1])/f'oo{t}.npz') if not w[3]] for t in s.HELD}; on={t:v for t,v in on.items() if v}
*_,null=s.tests(on,100)
for mg in mgs:
    hit=[]; right=[]
    for _ in range(12):
        fake={}; R={}
        for t,v in on.items():
            R[t]=r=s.rng.uniform(14,35); fake[t]=[(s.plant(s.copy(h),fs,r*np.exp(.08*s.rng.standard_normal()),mg),fs) for h,fs in v]
        a,pa,b,pb,each,_=s.tests(fake,null=null); hit.append((pa<.025,pb<.025)); right+= [abs(np.log(each[t][2]/R[t]))<.12 for t in on]
    print(mg,'mg: test1 %.0f%% test2 %.0f%%, common rate right in %.0f%% of tags'%(*(100*np.mean(hit,0)),100*np.mean(right)),flush=True)
