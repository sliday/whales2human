"""Header of every file against the catalogue. Prints no notes."""
import csv,sys,collections,pathlib,soundfile as sf
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import load
load.SRC=pathlib.Path('.')
w=csv.writer(open('tech.csv','w')); w.writerow('id tape cue cut_size nc rate_cat rate_flac nch frames dur'.split())
for r in load.rows():
    if not load.sperm(r): continue
    f=pathlib.Path('flac')/(r['record_number']+'.flac')
    if not f.exists() or not f.stat().st_size: print('missing',f); continue
    try: i=sf.info(str(f))
    except Exception as e: print('bad',f,e); continue
    s=r['signal']; w.writerow([r['record_number'],r['record_number'][:5],s['position']['_source_cu'],s['cut_size'],r['sound']['channel']['_source_nc'],r['sound']['sample_rate'],i.samplerate,i.channels,i.frames,round(i.frames/i.samplerate,3)])
