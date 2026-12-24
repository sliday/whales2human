"""Require agreement at event and control level for both implementations."""
import json
import math
import sys
from pathlib import Path


def compare(analysis,recount):
    ref = {tuple(e['rows']):e for e in recount['events']}
    data = {tuple(e['rows']):e for e in analysis['events']}
    excluded = {tuple(e['rows']) for e in analysis['withheld']}
    assert len(ref)==len(data)+len(excluded)==51 and set(ref)==set(data)|excluded
    assert {k for k,x in ref.items() if not x['shifts']} == excluded
    metrics = dict(pitch='pitch', sd_norm='norm_sd', rms_delta='rms_change', all_three='all')
    for key, row in data.items():
        check = ref[key]
        assert row['date']==check['day'] and row['shifts']==check['shifts']
        for main,alt in zip(row['flags'],[check['case'], *check['controls']],strict=True):
            for m,k in metrics.items():
                assert main[m]==alt[k], (key,m,main,alt)
    for day,stats in recount['days'].items():
        for m,k in metrics.items():
            mine = analysis['metrics'][m]['days'][day]
            assert mine['n']==stats['n'] and mine['yes']==stats[k]['hits']
            assert math.isclose(mine['gain'],stats[k]['gain'],abs_tol=1e-12)
    pitch = analysis['metrics']['pitch']
    assert math.isclose(pitch['gain'],recount['pitch_gain'],abs_tol=1e-12)
    for d,score in recount['omit'].items():
        assert math.isclose(pitch['omit'][d],score,abs_tol=1e-12)
    a,b = pitch['signflip']
    assert a/b==recount['sign_tail']
    print('All checks agree:',len(data),'eligible,',len(excluded),'excluded,',
          sum(len(x['shifts']) for x in data.values()),'controls,',len(metrics),'endpoints.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    compare(*(json.loads(Path(x).read_text()) for x in sys.argv[1:]))
