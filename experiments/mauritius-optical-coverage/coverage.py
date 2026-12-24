import csv, math, hashlib, collections, bisect, pathlib, sqlite3, sys
p=pathlib.Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d'
rows=list(csv.DictReader(p.open()))
def finite(x):
    try: return math.isfinite(float(x))
    except (TypeError,ValueError): return False
def is_one(x): return finite(x) and float(x)==1
def named(x): return (x.get('final_ID') or '').strip() in {'Ali','Daren'}
def visible(x): return all(finite(x[k]) for k in ('ref_anat_x_fov','ref_anat_y_fov'))
def group(x): return x['session_id'],x['scene_id']
def qualifies(x): return named(x) and visible(x) and all(is_one(x[k]) for k in ('focal','optical_subset')) and finite(x['T_H0_loc'])
g=collections.defaultdict(list); t=collections.defaultdict(lambda:collections.defaultdict(list))
for x in rows:
    g[group(x)].append(x)
    if qualifies(x): t[group(x)][x['final_ID'].strip()].append(float(x['T_H0_loc']))
print('All rows',len(rows),'named',sum(map(named,rows)),'finite optical positions',sum(map(visible,rows)),'strict qualifying',sum(map(qualifies,rows)))
print('session,scene,all,named,finite_xy,strict_Ali,strict_Daren,duplicates')
for k,v in sorted(g.items()):
    a,b=(t[k][id] for id in ('Ali','Daren'))
    print(*k,len(v),sum(map(named,v)),sum(map(visible,v)),len(a),len(b),sum(len(s)-len(set(s)) for s in (a,b)),sep=',')
db=sqlite3.connect(':memory:')
db.execute('CREATE TABLE t(session,scene,animal,t REAL)')
db.executemany('INSERT INTO t VALUES (?,?,?,?)',[(k[0],k[1],n,v) for k,d in t.items() for n,l in d.items() for v in l])
print('session,scene,sender,eligible,other_within_33ms,other_within_100ms,other_within_250ms,other_in_both_1s_windows')
for k,dd in sorted(t.items()):
    if not dd['Ali'] or not dd['Daren']: continue
    for name,other in [('Ali','Daren'),('Daren','Ali')]:
        a,b=sorted(dd[name]),sorted(dd[other])
        count=[]
        for dt in [1/30,.1,.25]:
            n=sum(bisect.bisect_right(b,x+dt)>bisect.bisect_left(b,x-dt) for x in a)
            sql=db.execute('SELECT COUNT(*) FROM t a WHERE a.session=? AND a.scene=? AND a.animal=? AND EXISTS (SELECT 1 FROM t b WHERE b.session=a.session AND b.scene=a.scene AND b.animal<>a.animal AND b.t>=a.t-? AND b.t<=a.t+?)',(*k,name,dt,dt)).fetchone()[0]
            assert n==sql, (k,name,dt,n,sql)
            count.append(n)
        both=sum(bisect.bisect_left(b,x)>bisect.bisect_left(b,x-1) and bisect.bisect_right(b,x+1)>bisect.bisect_right(b,x) for x in a)
        sql=db.execute('SELECT COUNT(*) FROM t a WHERE a.session=? AND a.scene=? AND a.animal=? AND EXISTS (SELECT 1 FROM t b WHERE b.session=a.session AND b.scene=a.scene AND b.animal<>a.animal AND b.t>=a.t-1 AND b.t<a.t) AND EXISTS (SELECT 1 FROM t b WHERE b.session=a.session AND b.scene=a.scene AND b.animal<>a.animal AND b.t<=a.t+1 AND b.t>a.t)',(*k,name)).fetchone()[0]
        assert both==sql
        print(*k,name,len(a),*count,both,sep=',')
print('Independent SQL count agrees with bisect; conditional click-based coverage only.')
