"""Exploratory coverage audit; no movement or acoustic features scored."""
import collections
import hashlib
import json
import lzma
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

HASHES = {
    "paper.pdf": "6d15a1a87c8647be5715d0208dfb3f7158c4287594b23977bff37f34ba26ea23",
    "newsletter.pdf": "d1e70690d376e1d2cc264ebddf04edc2dfffd1d51166c55b657ed0196a42300d",
    "odyssey-official.pdf": "a1bae002ac10bda681967c4755ce2734f9ed97385b92e8b856bb597391bcb465",
    "pbs.html": "ebc962a40c00ac419cb214884e0b0786bb46b10b984d63e472fc0de73a9b12f1",
    "spermwhale_group_mp3.mp3": "c6b2a3797948ae4f9d2517ba6fcf7c54670d2f0ef8f3a7c24ed7c1853590e638",
    "spermwhale_coda_mp3.mp3": "9f346f82bce622a1dd25d414d1ea7a9b9c12c1ec4e0c5868f7cee94168a82e56",
    "2spermwhale_clicks_mp3.mp3": "42f48b1861973bc42fc521d1473f71896622d4166284d89216de6fb724793755",
    "gbif-early-region.json": "725bbd6e070d751cfc48cf212dc4b3f2d04b40fd1fce36a107bb1dde8a8d95dc",
    "gbif-odyssey-region.json": "895e98c4fc942ab7d7a88a36b939ef457d89aa6b53c9aed51a7fd67ff354269a",
    "gbif-mir-region.json": "895e98c4fc942ab7d7a88a36b939ef457d89aa6b53c9aed51a7fd67ff354269a",
    "watkins.json.xz": "d2399a2a9738d9a4161112aff15e9c2f1a25ed2ba4867e7c43919f41f73f5e1e",
}

def pdftxt(name):
    return subprocess.check_output(["pdftotext", "-layout", str(root / name), "-"]).decode()

def clock(s):
    h, m = map(int, s.split(":"))
    return 60 * h + m

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.words = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs).get("href", ""))
    def handle_data(self, data):
        self.words.append(data)

if len(sys.argv) != 2:
    raise SystemExit("usage: python sri_lanka_audit.py DATA_DIR")
root = pathlib.Path(sys.argv[1])
for filename, sha in HASHES.items():
    observed = hashlib.sha256((root / filename).read_bytes()).hexdigest()
    if observed != sha:
        raise SystemExit(f"changed snapshot: {filename}: {observed}")

p = pdftxt("paper.pdf")
block = p.split("Following observations were made in April, 2013 (Figure 5):", 1)[1].split("On April\n", 1)[0]
days = re.split(r"April (\d+)th\.", block)
print("Mir 2013 survey; printed observation notes")
assert len(days) == 9, len(days)
for day, content in zip(days[1::2], days[2::2]):
    labels = re.findall(r"\b\d{1,2}:\d{2}\b", content)
    print(f"  day {day}: {len(labels)} clock labels")
# No row-level timestamp or source assignment; only literal narrative times.
print("  printed first clang to male sighting (minutes):", clock("15:31") - clock("07:45"))
print("  printed male sighting to later jaw-clap sighting (minutes):", clock("16:03") - clock("15:31"))
print("  first figure 3 counts (manual transcription; compare OCR):")
# Visual verification of original Figure 3 printed count/percent pairs.
fig3 = [(36,330),(20,183),(7,64),(44,404),(4,37)]
with tempfile.TemporaryDirectory() as d:
    target = pathlib.Path(d) / "fig"
    subprocess.run(["pdfimages", "-f","5","-l","5","-png",str(root / "paper.pdf"),str(target)],check=True)
    ocr = subprocess.check_output(["tesseract",str(target)+"-000.png","stdout","--psm","11"],stderr=subprocess.DEVNULL).decode()
ocr_pairs = [(int(n),int(a)*10+int(b)) for a,b,n in re.findall(r"(\d+)\.(\d)%\s*\((\d+)\)",ocr)]
assert sorted(ocr_pairs) == sorted(fig3), ocr_pairs
print("  count sum:", sum(n for n,_ in fig3), "percent sum:", f"{sum(p for _,p in fig3)/10:.1f}")
# A denominator with all five percentages within half a tenth of a percentage point.
denoms = [d for d in range(1,10001) if all(abs(2000*n-2*p*d)<=d for n,p in fig3)]
print("  common compatible denominators 1..10000:", denoms)
print("  nominal polling fraction (5 min / 30 min):", f"{5/30:.6f}")
newsletter = " ".join(pdftxt("newsletter.pdf").split())
print("  newsletter references Mir and Sri Lanka:", bool(re.search(r"\bMir\b",newsletter)), "Sri Lanka" in newsletter)

o = pdftxt("odyssey-official.pdf")
row = re.search(r"(?m)^Sperm whale\s+(\d+)\s+(\d+)",o)
effort = re.search(r"1,106 acoustic stations were conducted during the 624 hours",o)
ac = re.search(r"whales \(n = (\d+); 11%\)",o)
assert row and effort and ac
print("Odyssey 2003 survey")
print("  sperm visual group sightings / summed individual estimate:", *row.groups())
print("  acoustic stations / hours / sperm detections:", 1106,624,ac[1])
print("  sperm acoustic detection/station fraction:", f"{int(ac[1])/1106:.6f}")
page=Links()
page.feed((root / "pbs.html").read_text(errors="replace"))
print("Odyssey PBS audio excerpt inventory")
for f in sorted(n for n in HASHES if n.endswith(".mp3")):
    assert "../mp3/"+f in page.links
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=codec_name,sample_rate,channels:format=duration:format_tags","-of","json",str(root / f)]))
    stream,fmt=meta["streams"][0],meta["format"]
    print(f"  {f}: {stream['codec_name']} {stream['sample_rate']} Hz {stream['channels']} channels, {float(fmt['duration']):.3f}s, format tags={len(fmt.get('tags',{}))}")
print("  Bismarck Sea group label present:", "Bismarck Sea" in " ".join(page.words))

print("GBIF exact-species geographic/date search, complete pages")
for w in ("early","odyssey","mir"):
    d=json.loads((root / ("gbif-"+w+"-region.json")).read_text())
    assert d["endOfRecords"] and d["count"]==len(d["results"])
    assert all(r.get("species")=="Physeter macrocephalus" for r in d["results"])
    print(f"  {w}: rows={d['count']}; organismID={sum(bool(r.get('organismID')) for r in d['results'])}; media={sum(bool(r.get('media')) for r in d['results'])}; behavior={sum(bool(r.get('behavior')) for r in d['results'])}")
    print("    datasets:", dict(sorted(collections.Counter(r["datasetKey"] for r in d["results"]).items())))
    print("    basis-of-record:",dict(sorted(collections.Counter(r.get("basisOfRecord","") for r in d["results"]).items())))

# Existing Watkins cut catalogue uses a concatenated sequence of JSON objects.
s=lzma.open(root / "watkins.json.xz","rt").read()
decoder=json.JSONDecoder()
i=0
count=named=geo=0
region=re.compile(r"\b(?:sri\s*lanka|ceylon|trincomalee|batticaloa|galle|mirissa|tulip)\b",re.I)
while i<len(s):
    while i<len(s) and s[i].isspace():
        i+=1
    if i==len(s):
        break
    r,i=decoder.raw_decode(s,i)
    count+=1
    loc=r.get("location",{})
    named+=bool(region.search(" ".join(loc.get("name",[]) or [])+" "+str(r.get("note",""))))
    geo+=any(4<=z["lat"]<=11 and 77<=z["lon"]<=84 for z in loc.get("coordinates",[])
             if isinstance(z.get("lat"),(float,int)) and isinstance(z.get("lon"),(float,int)))
print(f"Watkins converted metadata: records={count}; regional name/note hits={named}; regional coordinate hits={geo}")
print("Gate: no verified aligned A-specific cue and independently tracked B history and future motion. No eligible group or score.")
