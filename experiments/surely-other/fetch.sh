#!/bin/sh
# Copies the published tables of #2389 at a fixed commit into a folder outside the repository, and checks them.
# judged.csv of this folder is copied beside them, so that one list of checksums covers every input.
#   sh fetch.sh DATA
set -e
C=36414cc206ad0c36cfb5318c5f2c656f2c5220c7
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1/who" "$1/aeon" "$1/surely-other"
cp "$here/judged.csv" "$1/surely-other/"
for f in $(awk '$2 !~ /judged/ {print $2}' "$here/inputs.sha256"); do
  curl -sSf -o "$1/$f" "https://raw.githubusercontent.com/DenisSergeevitch/whales2human/$C/experiments/$f"
done
cd "$1" && sha256sum -c "$here/inputs.sha256"
