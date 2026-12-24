"""Read primary materials locally for scholarly use; never place them under the checkout."""
import argparse
import hashlib
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen

import numpy as np
import fitz

SOURCES = {
    "7200900F.flac": ("https://archive.org/download/wmmsdb/7200900F.flac",
       "b7fa2d2c38a94b473048adc5252c12e13efffc908ed3f9edc87bc8e9b4fe0d47"),
    "oceanusv2002wood.pdf": ("https://archive.org/download/oceanusv2002wood/oceanusv2002wood.pdf",
       "19ba2e56ad359ab935c4f71db8d872c80c7e01817d2072dfd2cd73e85b257802"),
    "7200900P.flac": ("https://archive.org/download/wmmsdb/7200900P.flac",
       "e9ac1df7290fd8837f04c5ed377947f9fda8eb3d869fa3fcef0fcc9e34b56b52"),
}

def source(cache, name, fetch=False):
    """Return byte-verified source if already present, optionally retrieve one published source."""
    target = Path(cache).resolve() / name
    root = Path(__file__).resolve().parents[2]
    if target.is_relative_to(root):
        raise ValueError("Keep third-party files outside the repository.")
    url, want = SOURCES[name]
    if not target.exists() and fetch:
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix+'.part')
        with urlopen(Request(url, headers={"User-Agent":"Academic archival recording replay"}), timeout=90) as r:
            with tmp.open('wb') as f:
                while chunk := r.read(1048576):
                    f.write(chunk)
        if hashlib.sha256(tmp.read_bytes()).hexdigest() != want:
            raise ValueError(f"Unexpected downloaded bytes for {name}; keeping the original target untouched")
        tmp.replace(target)
    if hashlib.sha256(target.read_bytes()).hexdigest() != want:
        raise ValueError(f"Wrong digest for {name}")
    return target

def channels(f):
    data = subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(f),"-c:a","pcm_s16le","-f","s16le","-"])
    u = np.frombuffer(data,dtype="<i2")
    if len(u) != 9368061:
        raise ValueError("F decoder length mismatch")
    n = (len(u)-5)//4
    return {k:u[offset::4][lead:lead+n] for k,offset,lead in [('G',3,0),('H',0,1),('I',1,1),('J',2,1)]}

def panel(f):
    """Read rectangle edges and eleven ruler ticks in Fig. 8. Do not export or reproduce the image."""
    with fitz.open(f) as document:
        page = document[60]
        pix = page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=fitz.Rect(15,24,471,210),colorspace=fitz.csGRAY,alpha=False)
        im = np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
    tick = []
    for i in range(11):
        c = 31 + 105.6*i
        left,right = int(c-4),int(c+5)
        strength = (255-im[352:366,left:right].astype(float)).sum(0)
        tick.append(left+np.where(strength>.72*strength.max())[0].mean())
    scale,offset = np.polyfit(np.arange(11)*5,tick,1)
    boxes = []
    for brightness in [160,180,200,220]:
        rows=[]
        for top,bot,n_edges in [(251,276,20),(284,309,18)]:
            cols=np.where((im[top:bot]<brightness).sum(0)>=15)[0]
            blocks=np.split(cols,np.where(np.diff(cols)>1)[0]+1)
            edges=np.array([b.mean() for b in blocks if len(b) and b.mean()>15])
            if len(edges)!=n_edges: raise ValueError("Cannot read the plotted panel")
            rows.append((edges.reshape(-1,2)-offset)/scale)
        all_boxes=np.empty((19,2));all_boxes[::2]=rows[0];all_boxes[1::2]=rows[1]
        boxes.append(all_boxes)
    return np.median(boxes,axis=0)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--long-check",action="store_true",help="also retrieve 19-minute same-date comparison")
    args=parser.parse_args()
    for name in list(SOURCES)[:3 if args.long_check else 2]:
        path=source(args.cache,name,True)
        print(name,path.stat().st_size,SOURCES[name][1])
