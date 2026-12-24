"""Fetch only the small columns (times, names, forms) of the released labelled whistles, about 1 MB in all.

python3 -I fetch.py whistles.csv     (needs pyarrow; no sound is downloaded)
"""
import io,sys,csv,urllib.request,pyarrow.parquet as pq
BASE="https://huggingface.co/datasets/dolphinteam/OpenWhistle-Classification-Finetuning/resolve/1026daf811f1f134d98a977e0cdd1e1129692497/unbalanced/"
FILES=[f"train-{i:05d}-of-00006.parquet" for i in range(6)]+[f"validation-{i:05d}-of-00002.parquet" for i in range(2)]+[f"test-{i:05d}-of-00002.parquet" for i in range(2)]
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;s.t=0
        r=urllib.request.urlopen(urllib.request.Request(u,method="HEAD")); s.n=int(r.headers.get("Content-Length") or r.headers["X-Linked-Size"])
        s.u=r.url
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):
        s.p=o if w==0 else (s.p+o if w==1 else s.n+o);return s.p
    def read(s,n=-1):
        if n is None or n<0:n=s.n-s.p
        if n==0:return b""
        b=urllib.request.urlopen(urllib.request.Request(s.u,headers={"Range":f"bytes={s.p}-{s.p+n-1}"}),timeout=60).read()
        s.p+=len(b);s.t+=len(b);return b
    def readinto(s,b):
        d=s.read(len(b));b[:len(d)]=d;return len(d)
cols=["label","name","onset","offset","recording_duration","whistle_type","whistle_name","snr_db"]
names=['NSW_3','NSW_2','NSW_1','SW_Dana','SW_Luna','SW_Nana','SW_Neo','SW_Nikita','SW_Shy','SW_Yosefa']
out=csv.writer(open(sys.argv[1],"w",newline=""),lineterminator="\n"); out.writerow(["split","category"]+cols[1:])
for f in FILES:
    r=R(BASE+f);t=pq.ParquetFile(r).read(columns=cols).to_pydict()
    for i in range(len(t["label"])):
        out.writerow([f.split("-")[0],names[t["label"][i]]]+[t["name"][i]]+[f"{t[c][i]:.4f}" for c in("onset","offset","recording_duration")]+[t["whistle_type"][i],t["whistle_name"][i],"" if t["snr_db"][i] is None else f"{t['snr_db'][i]:.2f}"])
    print(f,len(t["label"]),r.t,file=sys.stderr)
