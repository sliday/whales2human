"""Extract only the Map Task XML dependencies for the T-1533 replay."""
import hashlib
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

EXPECTED = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
PREFIX = "maptaskv2-2/Data/"
ALLOWED = ("timed-units/", "moves/")


def main(archive, destination):
    archive, destination = Path(archive), Path(destination)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f"Map Task archive hash mismatch: {digest}")
    count = 0
    with ZipFile(archive) as z:
        for info in z.infolist():
            name = info.filename.replace("\\", "/")
            if not name.startswith(PREFIX) or not name.endswith(".xml"):
                continue
            rel_text = name[len(PREFIX):]
            if not rel_text.startswith(ALLOWED):
                continue
            rel = PurePosixPath(rel_text)
            if rel.is_absolute() or ".." in rel.parts:
                raise SystemExit(f"unsafe archive member: {name}")
            target = destination.joinpath(*rel.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(info))
            count += 1
    print(f"archive SHA-256 {digest}; extracted {count} XML files")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: extract_content_test_inputs.py archive.zip destination/Data")
    main(sys.argv[1], sys.argv[2])
