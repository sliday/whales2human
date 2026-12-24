"""Independent Decimal/pressure replay of two starts on opposite legs of the SAME Atwood dive."""
import argparse,csv,hashlib,json
from decimal import Decimal as D
from pathlib import Path
import numpy as np
from scipy.io import loadmat
EXPECTED={'S01/sperm-whale-dialogues.csv':'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2','S19A/retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','S06/sw15_061bprh10.mat':'3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'}
PAIRS=[((5500,5453),1),((5660,5646),-1)]
def pulses(row):
 v=[D(row['TsTo'])]
 for j in range(1,int(row['nClicks'])):
  d=D(row['ICI'+str(j)]);assert d.is_finite() and d>0;v.append(v[-1]+d)
 return v
def read(root,ids,tag,fullname,ident):
 ss,ret,mat=tuple(EXPECTED)
 for n,h in EXPECTED.items():
  with open(root/n,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 orig=list(csv.DictReader((root/ss).open(newline='')));table=list(csv.DictReader((root/ret).open(newline='')));var=loadmat(root/mat,variable_names=['p','fs'],squeeze_me=True);z=var['p'];assert var['fs']==10 and len(z)>200000
 r=[];depths=[];wearer_marks=[];gaps=[];data=[]
 for (a,b),phase in ids:
  pair=[]
  for k,no in enumerate((a,b)):
   cand=[u for u in table if u['Tag']==tag and u['codaNUM2018']==str(no)];assert len(cand)==1;u,=cand
   assert u['Name']==fullname and u['nClicks']=='5' and u['guy_coda_type']==u['decision_tree_coda_type']=='1+1+3'
   assert (u['Focal'],u['IDN'])==(('0.0','0') if k==0 else ('1.0',str(ident)))
   # S19A has a truncated REC in both bouts. Resolve from unique ORIGINAL time, every interval and role, never from phase.
   eq=[o for o in orig if o['REC'].startswith(tag) and o['Whale']==u['Whale'] and o['TsTo']==u['TsTo'] and o['nClicks']==u['nClicks'] and pulses(o)==pulses(u)];assert len(eq)==1
   pair+=eq
  x,y=pair; assert x['REC']==y['REC']=='sw061b003' and (x['Whale'],y['Whale'])==('2','1');t,v=pulses(x),pulses(y);assert t[0]+D('.020')<v[0]<t[-1]-D('.020')
  # Check other local role records of every positive or unknown length, count a malformed chain's onset, not a fabricated duration.
  rival=[]
  for o in orig:
   if o in pair or o['REC']!=x['REC']:continue
   try:tt=pulses(o)
   except (ValueError,AssertionError,ArithmeticError):tt=[D(o['TsTo'])]
   if tt[-1]>=t[0] and tt[0]<=max(t[-1],v[-1]):rival.append(o)
  assert not rival;elapsed=float(t[0]);i=round(elapsed*10);p=lambda dt:float(z[round((elapsed+dt)*10)])
  win=[p(u) for u in (-30,-16,-10,-4,0,4,10,16,30)]; guard=[float(phase*(p(bi+e)-p(ai+e))) for e in (-2,-1,0,1,2) for ai,bi in [(-16,-10),(-10,-4),(4,10),(10,16)]];assert min(guard)>1.2
  data.append(dict(coda_ids=[a,b],onset_s=float(v[0]-t[0]),before_fifth_s=float(t[-1]-v[0]),incoming_marks_by_wearer_start=sum(s<v[0] for s in t),incoming_onset_depth_m=p(0),wearer_onset_depth_m=float(z[round(float(v[0])*10)]),pre_post_pressure_about_incoming_m=win,minimum_directional_change_over_six_seconds_m=min(guard)))
  depths.append(i);wearer_marks.append(v[0]);gaps.append((np.diff(t),np.diff(v)))
 i,j=sorted(depths);assert (z[i:j+1]>10).all();left=np.flatnonzero(z[:i+1]<=10)[-1]+1;right=j+1+np.flatnonzero(z[j+1:]<=10)[0]; maxd=float(z[left:right].max());nadir=(left+np.argmax(z[left:right]))/10
 assert i<nadir*10<j
 return dict(cases=data,one_wet_dive=True,min_between_m=float(z[i:j+1].min()),deepest_during_dive_m=maxd,nadir_after_downstroke_s=nadir-i/10,ascent_entry_after_nadir_s=j/10-nadir,incoming_separation_rounded_to_pressure_grid_s=round((j-i)/10,1),wearer_separation_s=float(abs(wearer_marks[1]-wearer_marks[0])),largest_gap_discrepancies_ms=[float(max(abs(x-y)))*1000 for x,y in zip(*gaps)],scope='Inferred temporal labels; no waveform/sender identity check on these two later excerpts.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();print(json.dumps(read(a.root,PAIRS,'sw061b','ATWOOD',5586),indent=2))
