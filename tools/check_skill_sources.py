"""Verify bundled K-Dense assets and optionally a separately obtained upstream tree."""

import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / ".agents" / "skills"
PIN = "a25cf9ec00e2745d03f8704acf6f6919694ccd9a"


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Different bytes: {path}")


def verify(upstream):
    seen = set()
    for line in (HERE / "k-dense.sha256").read_text().splitlines():
        digest, name = line.split()
        if name in seen or ".." in Path(name).parts or Path(name).is_absolute():
            raise ValueError(name)
        seen.add(name)
        if upstream:
            check(upstream / name, digest)
        if name == "LICENSE.md":
            check(HERE / "K-Dense-LICENSE.md", digest)
        elif name.endswith("/SKILL.md"):
            local = HERE / Path(name).relative_to("skills")
            if PIN + "/" + name.removesuffix("/SKILL.md") not in local.read_text():
                raise ValueError(f"Missing upstream link: {name}")
        else:
            check(HERE / Path(name).relative_to("skills"), digest)
    if len(seen) != 8 or "LICENSE.md" not in seen:
        raise ValueError("Check upstream inventory")
    print(
        "Bundled assets and links OK.",
        "Upstream bytes OK." if upstream else "Upstream bytes unchecked.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--upstream", type=Path)
    verify(p.parse_args().upstream)
