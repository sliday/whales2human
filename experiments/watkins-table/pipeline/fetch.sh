#!/bin/bash
# fetch every listed cut once and check it against the listed SHA-1
mkdir -p flac; cut -c43- sha1.txt | xargs -P 6 -I{} sh -c '[ -s flac/{} ] || curl -sfL --retry 5 --retry-delay 3 --max-time 300 https://archive.org/download/wmmsdb/{} -o flac/{}'
(cd flac && sha1sum --quiet -c ../sha1.txt) || { echo "some files are missing or not complete: delete them and run again" >&2; exit 1; }
echo done $(ls flac | wc -l)
