"""Reproduce the two-tag checks using only local originals. No downloads."""
from pathlib import Path
import subprocess
import sys
import json
import math


def run(program, *args, save=None):
    task=[sys.executable,'-B',Path(__file__).with_name(program+'.py'),*args]
    p=subprocess.run(task,check=True, text=True, stdout=subprocess.PIPE)
    if save:
        save.write_text(p.stdout,encoding='utf-8')
    else:
        print(p.stdout.strip())


def check(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:
            check(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):
            check(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-10)
    else:
        assert a==b


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit('Use python experiments/replay_settling.py INPUT_DIR NEW_OUTPUT_DIR')
    root,dest=map(Path,sys.argv[1:])
    dest.mkdir(parents=True,exist_ok=False)
    table,folder=root/'retagged.csv',root/'S06'
    score,alt,graph=dest/'analysis.json',dest/'independent.json',dest/'overlap.json'
    run('recount_quiet',table,folder,save=dest/'reference.txt')
    run('quiet_offsets',table,folder,save=dest/'offsets.txt')
    run('matched_settling',root,score)
    run('check_matched',table,folder,save=alt)
    run('verify_settling',score,alt)
    run('settling_overlap',table,score,graph)
    run('test_matched_settling',table,score,graph)
    run('settling_nearby',table,score,save=dest/'nearby.json')
    expected=Path(__file__).resolve().parents[1]/'results'
    if expected.exists() and (expected/'analysis.json').exists():
        for path in dest.glob('*.json'):
            check(json.loads((expected/path.name).read_text()),json.loads(path.read_text()))
        print('Reproduction matches the saved JSON results, tolerance 1e-10.')
