"""Retrieve only the two annotations and seven motion files for T-353."""
import hashlib
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).with_name("lead-runs")
DEV = ("114b", "119b", "061b", "078a", "085a", "090b")
REPLAY = ("103a",)
# Same S06 v2 ZIP as lead-runs/motion.tsv. Additional ranges from T-287.
EXTRA = {
    "sw14_119bprh10.mat": (52236160, 626995915, 676034664, "aee25f53-1201-420d-abaf-8125b012f5c8"),
    "sw15_090bprh10.mat": (46236544, 400662416, 443835713, "47108743-c5e1-4ebc-a4c4-f35ef2bf8df0"),
}


def inputs(root):
    for line in (HERE / "inputs.tsv").read_text().splitlines():
        key, digest, _, url = line.split("\t")
        if key in ("S01", "S19A"):
            name = "roles.csv" if key == "S19A" else "dialogues.csv"
            yield key, (root / name, digest, url, None)
    for line in (HERE / "motion.tsv").read_text().splitlines():
        name, digest, size, i, j, url = line.split("\t")
        if name[5:9] in DEV + REPLAY:
            yield name[5:9], (root / name, digest, url, (size, i, j))
    for line in (HERE.parent / "inputs.sha256").read_text().splitlines():
        digest, path = line.split()
        name = Path(path).name
        if name in EXTRA:
            size, i, j, uid = EXTRA[name]
            url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
            yield name[5:9], (root / name, digest, url, (size, i, j))


def verified(root, keys):
    files = dict(inputs(root))
    for key in keys:
        path, digest, *_ = files[key]
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected input " + path.name)
        yield path


if __name__ == "__main__":
    obtain = runpy.run_path(str(HERE / "fetch.py"))["obtain"]
    for _, job in inputs(Path(sys.argv[1])):
        obtain(job)
