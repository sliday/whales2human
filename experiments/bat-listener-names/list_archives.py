"""List what is inside the figshare archives by range request (about 27 MB). usage: python3 -I list_archives.py ZIPDIR.json"""
import urllib.request,json,struct,sys
OUT=sys.argv[1]; tot=0
def get(u,a,b):
    global tot
    for k in range(5):
        try:
            r=urllib.request.Request(u,headers={'Range':f'bytes={a}-{b}'})
            d=urllib.request.urlopen(r,timeout=60).read(); tot+=len(d); return d
        except Exception as e: err=e
    raise err
arts=json.load(urllib.request.urlopen('https://api.figshare.com/v2/collections/3666502/articles?page_size=100'))
want={}
for a in arts:
    t=a['title'].split()
    if t[:5]==['Egyptian','fruit','bat','vocalizations','files'] and t[-1].isdigit(): want['files'+t[-1]]=a['id']
res={}
for name in sorted(want):
    if name<'files201': continue
    d=json.load(urllib.request.urlopen(f"https://api.figshare.com/v2/articles/{want[name]}"))
    f=d['files'][0]; u=f['download_url']; n=f['size']
    tail=get(u,n-70000,n-1)
    i=tail.rfind(b'PK\5\6'); ne,cs,co=struct.unpack('<HII',tail[i+10:i+20])
    if co==0xffffffff or ne==0xffff or cs==0xffffffff:
        j=tail.rfind(b'PK\6\6'); ne,_,cs,co=struct.unpack('<QQQQ',tail[j+24:j+56])
    cd=get(u,co,co+cs-1); p=0; m=[]
    while cd[p:p+4]==b'PK\1\2':
        meth=struct.unpack('<H',cd[p+10:p+12])[0]; c,uu=struct.unpack('<II',cd[p+20:p+28]); nl,xl,cl=struct.unpack('<HHH',cd[p+28:p+34]); off=struct.unpack('<I',cd[p+42:p+46])[0]
        fn=cd[p+46:p+46+nl].decode('latin1'); x=cd[p+46+nl:p+46+nl+xl]; q=0
        while q<len(x):
            h,l=struct.unpack('<HH',x[q:q+4])
            if h==1:
                v=x[q+4:q+4+l]; w=0
                if uu==0xffffffff: uu=struct.unpack('<Q',v[w:w+8])[0]; w+=8
                if c==0xffffffff: c=struct.unpack('<Q',v[w:w+8])[0]; w+=8
                if off==0xffffffff: off=struct.unpack('<Q',v[w:w+8])[0]
            q+=4+l
        m.append((fn,meth,c,uu,off)); p+=46+nl+xl+cl
    res[name]=dict(url=u,size=n,md5=f['supplied_md5'],entries=m)
    print(name,n,len(m),ne,m[1],round(sum(z[2] for z in m)/max(1,sum(z[3] for z in m)),3),flush=True)
json.dump(res,open(OUT,'w')); print('bytes',tot)
