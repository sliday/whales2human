"""Offline test suite for tools/check_pr_hygiene.py.

Usage:
    python3 -I tools/test_pr_hygiene.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("check_pr_hygiene.py")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def init_repo(
    repo: Path,
    seed_hash: str,
    extra_hash: str,
    filename_first_hash: str,
    project_hash: str,
    project_bytes: bytes,
) -> None:
    run(["git", "init", "-b", "main"], cwd=repo)
    run(["git", "config", "user.email", "test@example.com"], cwd=repo)
    run(["git", "config", "user.name", "Test"], cwd=repo)
    (repo / "experiments").mkdir()
    (repo / "experiments" / "inputs.sha256").write_text(f"{seed_hash}  S01/fake_dataset.csv\n", encoding="utf-8")
    (repo / "experiments" / "extra-archive.sha256").write_text(
        f"{extra_hash}  S429C/ListOfTagsUsed.txt\n{project_hash}  experiments/beam-trials.csv\n",
        encoding="utf-8",
    )
    (repo / "experiments" / "martinique.sha256").write_text(
        f"# filename-first format\npeerj-13-19614-s001.wav {filename_first_hash}\n",
        encoding="utf-8",
    )
    (repo / "experiments" / "beam-trials.csv").write_bytes(project_bytes)
    (repo / "README.md").write_text("# Seed\n", encoding="utf-8")
    run(["git", "add", "."], cwd=repo)
    run(["git", "commit", "-m", "Base"], cwd=repo)


def main() -> None:
    dataset_bytes = b"col1,col2\n1,2\n"
    dataset_sha = hashlib.sha256(dataset_bytes).hexdigest()
    extra_bytes = b"tag1,tag2\n9,8\n"
    extra_sha = hashlib.sha256(extra_bytes).hexdigest()
    filename_first_bytes = b"RIFFfakeaudio"
    filename_first_sha = hashlib.sha256(filename_first_bytes).hexdigest()
    head_only_bytes = b"new_data,123\n"
    head_only_sha = hashlib.sha256(head_only_bytes).hexdigest()
    project_bytes = b"trial,val\n1,42\n"
    project_sha = hashlib.sha256(project_bytes).hexdigest()

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo, dataset_sha, extra_sha, filename_first_sha, project_sha, project_bytes)

        # 1. Clean branch passes (even when shared LOG.md exceeds --max-bytes and a committed project file is kept)
        run(["git", "checkout", "-b", "clean-pr", "main"], cwd=repo)
        (repo / "analysis.py").write_text("print('clean')\n", encoding="utf-8")
        (repo / "LOG.md").write_text("row\n" * 600, encoding="utf-8")
        run(["git", "add", "analysis.py", "LOG.md"], cwd=repo)
        run(["git", "commit", "-m", "Clean PR"], cwd=repo)
        ok = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "--base", "main", "--head", "clean-pr", "--max-bytes", "1024"])
        assert ok.returncode == 0 and "HYGIENE PASS" in ok.stdout, f"{ok.stdout} {ok.stderr}"
        assert "3 manifests, 4 hashes" in ok.stdout and "local-path, and secret checks" in ok.stdout, ok.stdout

        # 2. Dirty branch catches extension, size, second manifest, source copied to experiments/<entry>,
        #    filename-first manifest entry renamed to .txt, deleted-checksum bypass attempt, bare home path, and secret
        run(["git", "checkout", "-b", "dirty-pr", "main"], cwd=repo)
        (repo / "notebook.ipynb").write_text("{}", encoding="utf-8")
        (repo / "copied_data.csv").write_bytes(dataset_bytes)
        (repo / "experiments" / "S429C").mkdir(parents=True)
        (repo / "experiments" / "S429C" / "ListOfTagsUsed.txt").write_bytes(extra_bytes)
        # Attempt to bypass by removing extra_sha from extra-archive.sha256 while adding at experiments/<entry>
        (repo / "experiments" / "extra-archive.sha256").write_text(f"{project_sha}  experiments/beam-trials.csv\n", encoding="utf-8")
        # Renamed copy of a recording listed in filename-first format (escapes extension check, must be caught by SHA)
        (repo / "renamed_recording.txt").write_bytes(filename_first_bytes)
        (repo / "head_only.csv").write_bytes(head_only_bytes)
        with (repo / "experiments" / "inputs.sha256").open("a", encoding="utf-8") as mf:
            mf.write(f"{head_only_sha}  S02/head_only.csv\n")
        (repo / "big.txt").write_bytes(b"a" * 2048)
        fake_tok = "ghp_" + "A" * 36
        fake_home = "/ho" + "me/alice"
        (repo / "leaky.py").write_text(
            f'HOME_DIR = "{fake_home}"\nTOKEN = "{fake_tok}"\n',
            encoding="utf-8",
        )
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "Dirty PR"], cwd=repo)

        # Switch back to main so --head dirty-pr must read manifests from both merge-base and dirty-pr
        run(["git", "checkout", "main"], cwd=repo)
        bad = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "--base", "main", "--head", "dirty-pr", "--max-bytes", "1024",
        ])
        assert bad.returncode == 1
        err = bad.stderr
        assert "forbidden file extension '.ipynb'" in err, err
        assert "exceeds 1,024-byte limit" in err, err
        assert "matches external dataset 'S01/fake_dataset.csv' in experiments/inputs.sha256" in err, err
        assert "experiments/S429C/ListOfTagsUsed.txt: SHA-256 matches external dataset 'S429C/ListOfTagsUsed.txt' in experiments/extra-archive.sha256" in err, err
        assert "renamed_recording.txt: SHA-256 matches external dataset 'peerj-13-19614-s001.wav' in experiments/martinique.sha256" in err, err
        assert "matches external dataset 'S02/head_only.csv' in experiments/inputs.sha256" in err, err
        assert "absolute local path" in err, err
        assert "GitHub classic token" in err, err

        # 3. Non-comment manifest line without a 64-char SHA-256 checksum fails closed
        run(["git", "checkout", "-b", "bad-manifest", "main"], cwd=repo)
        with (repo / "experiments" / "martinique.sha256").open("a", encoding="utf-8") as mf:
            mf.write("peerj-13-19614-s002.wav not_a_valid_sha\n")
        run(["git", "add", "experiments/martinique.sha256"], cwd=repo)
        run(["git", "commit", "-m", "Bad manifest line"], cwd=repo)
        bm = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "--base", "main", "--head", "bad-manifest"])
        assert bm.returncode == 1 and "experiments/martinique.sha256:3: non-comment manifest line has no 64-char SHA-256 checksum" in bm.stderr, bm.stderr

        # 4. Unresolved base fails closed
        miss = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "--base", "no-such-ref", "--head", "clean-pr"])
        assert miss.returncode == 1 and "could not resolve merge-base" in miss.stderr

    # 5. Missing manifests fail closed (never silently skip source check)
    with tempfile.TemporaryDirectory() as tmp2:
        repo2 = Path(tmp2)
        run(["git", "init", "-b", "main"], cwd=repo2)
        run(["git", "config", "user.email", "test@example.com"], cwd=repo2)
        run(["git", "config", "user.name", "Test"], cwd=repo2)
        (repo2 / "README.md").write_text("# Empty\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo2)
        run(["git", "commit", "-m", "Base"], cwd=repo2)
        run(["git", "checkout", "-b", "p1", "main"], cwd=repo2)
        (repo2 / "a.py").write_text("print(1)\n", encoding="utf-8")
        run(["git", "add", "a.py"], cwd=repo2)
        run(["git", "commit", "-m", "Add a"], cwd=repo2)
        nom = run([sys.executable, "-I", str(TOOL), "--root", str(repo2), "--base", "main", "--head", "p1"])
        assert nom.returncode == 1 and "no experiments/**/*.sha256 manifests found" in nom.stderr, nom.stderr

    print("All check_pr_hygiene tests passed.")


if __name__ == "__main__":
    main()
