"""Recompute both analyses and independently verify the primary and secondary contrasts."""
import json
import os
from pathlib import Path
import math
import subprocess
import sys
import re


def execute(script,args,output):
    result=subprocess.run([sys.executable,'-B',Path(__file__).with_name(script+'.py'),*args],
                          check=True,stdout=subprocess.PIPE,text=True,
                          env={**os.environ,'PYTHONPATH':str(Path(__file__).resolve().parents[1])})
    output.write_text(result.stdout,encoding='utf-8')
    return json.loads(result.stdout) if output.suffix=='.json' else result.stdout


def verify_motion(a,b):
    maps=dict(primary='primary',source='other_tag',earlier='earlier',minus='minus_sample',
              plus='plus_sample',conditional='conditional',near='any_start',ext='external',
              disjoint='disjoint',wearer='own',all='all_roles')
    for orient in ('forward','reverse'):
        for original,target in maps.items():
            first=a[orient]['contrasts'][target]
            second=b[orient][original]
            assert first['n']==second['used'] and first['pairs']==second['contrasts'],target
            assert math.isclose(first['gain'],second['gain'],abs_tol=1.e-12),target
            for day,metric in first['days'].items():
                other=second['days'][day]
                assert metric['pairs']==other['contrasts']
                assert math.isclose(metric['gain'],other['gain'],abs_tol=1.e-12)
        agg=b[orient]['primary']
        for field in ('queries','full','any_start','external'):
            assert agg[field]==sum(f['ext']['kept' if field=='queries' else field]
                                   for f in a[orient]['flow'].values())
    print('Agreement on both orientations, eligibility and 22 motion contrasts.')


def verify_labels(a,text):
    for method,header in [('main','primary binary'),('same_excerpt','REC binary'),
                          ('depth','depth binary'),('uncertain_as_error','primary uncertain as disagreement')]:
        lines=text.split('\n'+header+'\n')[1].split('common strata')[0].strip().splitlines()
        assert len(lines)==len(a[method]['days_used'])
        for line in lines:
            date,n,c0,c1,gain=line.split()
            d=a[method]['days_used'][date]
            assert (d['groups'],d['n0'],d['n1'])==tuple(map(int,(n,c0,c1)))
            assert math.isclose(d['gain'],float(gain),abs_tol=1.e-12)
    raw=re.findall(r'binary disagreements / total (\d+) (\d+) including unresolved (\d+) (\d+)',text)
    assert len(raw)==2
    for level,vals in enumerate(raw):
        assert a['main']['raw'][str(level)]==list(map(int,vals[:2]))
        assert a['uncertain_as_error']['raw'][str(level)]==list(map(int,vals[2:]))
    print('Agreement on both label counts and all four daily analyses.')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=4:
        raise SystemExit('Use python experiments/mark-quality/replay_noise.py DATA NOISE NEW_RESULTS')
    root,noise,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=False)
    m=execute('visibility',[root,noise],out/'visibility.json')
    b=execute('visibility_check',[root],out/'motion_check.json')
    verify_motion(m,b)
    labels=execute('noise_agreement',[noise,root/'S06'],out/'labels.json')
    check=execute('verify_labels',[noise,root/'S06'],out/'label_check.txt')
    verify_labels(labels,check)
    click=execute('click_agreement',[noise, root/'S06'],out/'clicks.json')
    laplace=execute('check_laplace',[noise/'codasp_w_urn.csv'],out/'laplace.json')
    assert abs(click['models'][-1]['beta_urn']-laplace['beta_URN'])<.002
    for level in ('0','1'):
        assert laplace['urn'+level]==click['main']['raw'][level]
    print('Two mixed models agree on raw counts and agree within 0.002 on the noise coefficient.')
    execute('class_mix',[noise,root/'S06'],out/'composition.json')
    execute('visibility_diagnostics',[root,noise],out/'diagnostic.json')
    tol=execute('selection_tolerance',[root],out/'tolerance.json')
    audit=execute('audit_tolerance',[root],out/'tolerance_check.txt')
    for t,v in tol.items():
        section=audit.split('Tolerance '+t+'\n')[1].split('Tolerance ')[0]
        row=section.split('new: ')[1].splitlines()[0].split()
        assert [int(row[0]),int(row[1])]==[v['main']['n'],v['main']['yes']]
        gain=float(section.split('new: ')[1].split(' mean ')[1].split(' omit ')[0])
        assert abs(gain-100*v['main']['gain'])<1e-6
    print('Four full selection checks agree.')
    execute('april_trace',[root/'retagged.csv'],out/'april.json')
    for k in ('forward','reverse'):
        print(k,m[k]['contrasts']['primary']['gain'])
    print('Noise minus no noise',labels['main']['gain'])
