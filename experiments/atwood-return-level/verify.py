"""Reproduce one published event (default), or all documented controls (--full). No network unless --fetch.
Requires the surrounding repository's existing manifests. An absent, mismatched or unsupported input is an error.
"""
import argparse, ast, json, os, subprocess, sys
from pathlib import Path

def require(test, msg):
    if not test: raise ValueError(msg)
def within(x,y,delta): return abs(float(x)-y)<=delta

def main(root,fetch,full):
    scripts=Path(__file__).resolve().parent
    env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONOPTIMIZE',None)
    def run(name,args=(),can_fetch=False):
        extra=['--fetch'] if fetch and can_fetch else []
        v=subprocess.run([sys.executable,'-B',str(scripts/(name+'.py')),str(root),*args,*extra],
                         env=env,stdout=subprocess.PIPE,text=True,check=True)
        print('OK',name,' '.join(args),flush=True)
        return v.stdout
    run('inputs',can_fetch=True)
    detail=json.loads(run('replay'));cross=json.loads(run('check'))
    require(detail['independent_dates']==1 and len(detail['cues'])==8,'not the expected single encounter')
    q=detail['last_pair'];g=detail['gap_audio']
    require(q['shared_samples_per_channel']==cross['identical_samples']==139056 and cross['sample_lag']==112969,'physical join mismatch')
    require(all(within(x,158.86,.08) for x in q['before_fifth_ms']) and all(within(x,941.42,.08) for x in q['after_first_ms']),'timing mismatch')
    require(within(g['available'],18.2628,.002) and within(g['span'],30.2028,.002) and within(g['longest_missing'],2.7884,.003),'coverage changed')
    require(within(cross['seconds_to_10m'],56.7,.15) and cross['checked_seven']==7,'pressure/early count changed')
    early=[v['levels']['four_previous']['whole_cue_plus_2ms'] for v in detail['cues'][:-1]]
    require(within(max(early),.315,.003) and within(max(float(v)for k,v in cross['derivative_whole'].items()if k!='1415'),.363,.003),'level bound changed')
    print('MAIN: 7 complete earlier windows; 18.26/30.20 s released; 139056 shared frames; new start 159 ms before the fifth at the tag. No translation.')
    if not full:return
    run('inputs',['--all-starts'],True)
    v=json.loads(run('replay',['--all-starts']))
    require(v['last_pair']['shared_samples_per_channel']==139056,'expanded sound replay')
    s=run('gain_guard',['--all-starts'])
    require('eighth exceeds all seven: 24 of 24' in s and 'eighth reaches four-start reference: 0 of 24' in s,'gain comparison changed')
    s=run('return_clock',['--preceding','--injection-check'],True)
    require('7 30 False 1.0' in s and '30 30 False 1.5' in s,'synthetic control changed')
    m=json.loads(run('movement',['--both-tags'],True));require(within(m['wearer_depth_m']['-300'],607,1),'ascend baseline')
    x=json.loads(run('same_dive'));require(x['one_wet_dive'] and within(x['wearer_separation_s'],531.8164,.0001),'later-dive movement check')
    run('paired_case',['--detail'],True)
    s=run('other_wearers',can_fetch=True);require('288 field dates: 9' in s and '[2, 3, 2]' in s,'other dates check')
    s=run('timbre_and_pair',['--second-recorder'],True);require('6969 PINCHY reported hand, auto and per-click: i i iiiii' in s,'spectral cross-check')
    s=run('same_dive_inventory',['--precision-check'])
    summaries=[json.loads(row.split('|',2)[2])for row in s.splitlines()if '| one dive:' in row]
    require(len(summaries)==5 and all((v['original_wearer_marks'],v['broad_fives'],v['labels:a/aaaaa'],v['descending'],v['ascending'],v['ambiguous'])==(68,62,59,37,16,6) for v in summaries),'dive denominator')
    require([v['inside_other:descending']for v in summaries]==[11,12,12,12,12] and all(v['inside_other:ascending']==3 and v['inside_other:ambiguous']==2 for v in summaries),'precision sensitivity')
    for args,expected in [([],{0: 15, -8: 9, -7: 6, -6: 1, -5: 14, -4: 10, -3: 5, -2: 2, 2: 1, 3: 7, 4: 22, 5: 5, 6: 6, 7: 4, 8: 23}),(['--allow-other-overlaps'],{0: 23, -8: 12, -7: 7, -6: 1, -5: 16, -4: 17, -3: 5, -2: 3, 2: 3, 3: 10, 4: 28, 5: 7, 6: 8, 7: 5, 8: 26})]:
        lines=run('clock_shift',args).splitlines()
        counts=ast.literal_eval('{'+next(l.split('{',1)[1]for l in lines if l.startswith('offset seconds:')))
        require(counts==expected,'complete clock displacement table did not reproduce')
    s=run('two_adults',['--detail'],True);require('32 original excerpts; 14 disjoint sample-identical pairs' in s,'historical transfer')
    s=run('may_windows',can_fetch=True);require('forward all pairs 39 cue 3 control 4' in s and 'without-uncertain-B27 pairs 26 cue 2 control 1' in s,'May controls')
    s=run('receiver_motion_rivals',['--detail'],True)
    require('265 153 non-overlapping pairs: 5 readable pairs: 5 dates: 2 individuals:' in s and '22 146 non-overlapping pairs: 1 readable pairs: 1 dates: 1' in s and s.count('new >=25-degree turns: [0, 0]')==2,'receiver motion comparison changed')
    print('FULL: same-dive scope, timing sensitivity, shifted clocks, original speaker/body evidence and separate-date no-marked-cue controls reproduced.')

if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__);q.add_argument('data',type=Path)
    q.add_argument('--fetch',action='store_true',help='retrieve missing pinned sources into the supplied out-of-repository cache')
    q.add_argument('--full',action='store_true',help='run all optional controls (~0.7 GB cache; several minutes)')
    a=q.parse_args();main(a.data.resolve(),a.fetch,a.full)
