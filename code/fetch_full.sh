#!/bin/bash
# Download each GH Archive hour, summarize it, delete the raw file. Idempotent.
cd "$(dirname "$0")/.."
mkdir -p data/raw/gharchive data/hourly_full
fetch_one() {
  h="$1"; out="data/hourly_full/$h.csv.gz"; [ -f "$out" ] && return 0
  f="data/raw/gharchive/$h.json.gz"
  [ -s "$f" ] || curl -sfL -m 900 --retry 3 -o "$f" "https://data.gharchive.org/$h.json.gz" || { echo "FAIL $h"; return 1; }
  if python3 -I code/process_hour.py "$f" data/hourly_full; then rm -f "$f"; echo "done $h"; else rm -f "$f"; echo "CORRUPT $h"; return 1; fi
}
export -f fetch_one
xargs -a "${1:-code/hours_full.txt}" -P 8 -I{} bash -c 'fetch_one {}'
echo ALLDONE
