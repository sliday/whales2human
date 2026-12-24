"""Metadata-only screen for open caller ground truth (Stage 1 Hear, settled).

Queries public metadata endpoints only. No login, token or guestbook is used.
Raw responses go to OUTDIR (keep it outside the repository).

    python3 -I experiments/caller_truth_screen.py OUTDIR

See experiments/caller-truth-screen.md for the criteria and the verdicts.
"""
import json
import os
import sys
import urllib.error
import urllib.request

UA = {"User-Agent": "whales2human-caller-truth-screen/1.0"}

ENDPOINTS = {
    "dryad_ck4h0": "https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.ck4h0",
    "dryad_ck4h0_files": "https://datadryad.org/api/v2/versions/5453/files",
    "dryad_search": "https://datadryad.org/api/v2/search?q=sperm%20whale%20coda&per_page=50",
    "zenodo_search": "https://zenodo.org/api/records?q=%22sperm%20whale%22%20AND%20(coda%20OR%20codas%20OR%20localization%20OR%20tracking)&size=25&sort=mostrecent",
    "zenodo_search_p2": "https://zenodo.org/api/records?q=%22sperm%20whale%22%20AND%20(coda%20OR%20codas%20OR%20localization%20OR%20tracking)&size=25&page=2&sort=mostrecent",
    "dataverse_search": "https://dataverse.harvard.edu/api/search?q=%22sperm%20whale%22&type=dataset&per_page=50",
    "hf_dswp": "https://huggingface.co/api/datasets/orrp/DSWP",
    "mendeley_v2_files": "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2",
    "github_ceti": "https://api.github.com/orgs/Project-CETI/repos?per_page=100",
    # Added post hoc after review: evidence for rows 2 and 8 of the report.
    "mendeley_v2_meta": "https://data.mendeley.com/public-api/datasets/msvscjgtfp?version=2",
    "avatars_tree": "https://api.github.com/repos/Project-CETI/avatars-data/git/trees/HEAD?recursive=1",
}
# File download probes: only the HTTP status is recorded, the body is discarded.
PROBES = {
    "dryad_ck4h0_api_download": "https://datadryad.org/api/v2/files/28886/download",
    "dryad_ck4h0_web_download": "https://datadryad.org/stash/downloads/file_stream/28886",
}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read()
    except Exception as e:  # network failure: report, do not crash
        return None, "", repr(e).encode()


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    res = {}
    for key, url in ENDPOINTS.items():
        status, ctype, body = get(url)
        with open(os.path.join(outdir, key + ".json"), "wb") as f:
            f.write(body)
        res[key] = (status, body)
        print(f"{key}: HTTP {status}, {len(body)} bytes")
    for key, url in PROBES.items():
        status, ctype, body = get(url)
        print(f"{key}: HTTP {status}, {ctype or '-'}, {len(body)} bytes, starts {body[:60]!r}")

    def js(key):
        try:
            return json.loads(res[key][1])
        except Exception:
            return None

    d = js("dryad_ck4h0")
    if d:
        print("\nDryad ck4h0:", d.get("title"), "|", d.get("license"), "|", d.get("publicationDate"))
        ab = d.get("abstract") or ""
        i = ab.find("assigned to individuals")
        print("  attribution:", ab[i - 6:i + 80] if i >= 0 else "(phrase not found)")
    f = js("dryad_ck4h0_files")
    if f:
        for x in f["_embedded"]["stash:files"]:
            print("  file:", x["path"], x["size"], x["digestType"], x["digest"])

    d = js("dryad_search")
    if d:
        print("\nDryad search 'sperm whale coda': total", d.get("total"))
        for x in d.get("_embedded", {}).get("stash:datasets", []):
            print("  ", x.get("identifier"), "|", (x.get("title") or "")[:100])

    for key in ("zenodo_search", "zenodo_search_p2"):
        d = js(key)
        if d and "hits" in d:
            print(f"\n{key}: total", d["hits"]["total"])
            for r in d["hits"]["hits"]:
                m = r["metadata"]
                lic = (m.get("license") or {}).get("id")
                print("  ", r["id"], m.get("publication_date"), lic, "|", m["title"][:100])

    d = js("dataverse_search")
    if d and "data" in d:
        print("\nHarvard Dataverse search 'sperm whale': total", d["data"].get("total_count"))
        for x in d["data"].get("items", []):
            print("  ", x.get("global_id"), "|", (x.get("name") or "")[:100])

    d = js("hf_dswp")
    if d:
        files = [s["rfilename"] for s in d.get("siblings", [])]
        non_wav = [x for x in files if not x.endswith(".wav")]
        print("\nHF orrp/DSWP:", (d.get("cardData") or {}).get("license"), "|", len(files), "files;",
              "non-wav:", non_wav)

    d = js("mendeley_v2_files")
    if isinstance(d, list):
        names = sorted(x.get("filename", "") for x in d)
        print("\nMendeley msvscjgtfp v2 root files:", len(names))
        for n in names:
            print("  ", n)
    else:
        print("\nMendeley msvscjgtfp v2 root files: not returned (HTTP", res["mendeley_v2_files"][0], ")")

    d = js("mendeley_v2_meta")
    if isinstance(d, dict):
        desc = d.get("description", "")
        i = desc.lower().find("request")
        print("\nMendeley v2 description, around 'request':", repr(desc[max(0, i - 200):i + 60]) if i >= 0 else "(no 'request')")
    else:
        print("\nMendeley v2 description: not returned (HTTP", res["mendeley_v2_meta"][0], ")")

    d = js("avatars_tree")
    if isinstance(d, dict) and "tree" in d:
        dirs = sorted({"/".join(t["path"].split("/")[:2]) for t in d["tree"] if t["type"] == "blob" and "/" in t["path"]})
        coda = [t["path"] for t in d["tree"] if "coda" in t["path"].lower()]
        print("\navatars-data tree:", d.get("sha"), len(d["tree"]), "entries; top folders:", dirs[:30])
        print("  paths containing 'coda':", len(coda), coda[:10])

    d = js("github_ceti")
    if isinstance(d, list):
        print("\nProject-CETI GitHub repositories:", len(d))
        for x in sorted(d, key=lambda x: x["name"]):
            print("  ", x["name"], "|", (x.get("description") or "")[:90])
    else:
        print("\nProject-CETI GitHub: not returned (HTTP", res["github_ceti"][0], ")")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
