#!/bin/bash
# monterey_tables.sh later|development FOLDER: download the raw daily tables listed in monterey-tables.sha256
# into FOLDER and check the SHA-256 of each. Any failed, cut or changed file ends with an error.
set -euo pipefail
case ${1:-} in later) later=1 n=1443 ;; development) later=0 n=1197 ;; *) sed -n 2,3p "$0"; exit 2 ;; esac
list=$(cd "$(dirname "$0")" && pwd)/monterey-tables.sha256
u=https://raw.githubusercontent.com/woestreich/cachalot_seasonal/3b83f194c4cbd3851865e5a922436273975a0b54
mkdir -p "${2:?FOLDER is missing}"; cd "$2"
awk -v later=$later '!/^#/ {f = $3; sub(".*/", "", f); if ((substr(f, 6, 8) > 20181210) == later) print $1 "  " f}' "$list" > want
[ "$(wc -l < want)" = $n ]
awk -v later=$later -v u=$u '!/^#/ {f = $3; sub(".*/", "", f)
  if ((substr(f, 6, 8) > 20181210) == later) print "url = " u "/" $3 "\noutput = " f}' "$list" > get
curl -sS --fail --fail-early --retry 4 --parallel --parallel-max 6 -K get
sha256sum -c --quiet want
echo "$n tables, every SHA-256 as listed"
