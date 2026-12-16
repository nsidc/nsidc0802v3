#!/bin/bash
#
# run_apply_smoothing.sh
#
# Encode all of the TB files for both hemispheres for those dates
#
# Usage:
#   ./run_apply_smoothing.sh <start_YYYYMMDD> [<end_YYYYMMDD>]
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$(cd "$SCRIPT_DIR" && python -c 'import paths; print(paths.default_data_dir())')"
grddir="${DATA_DIR}/tb_gw1am2_grd"

shopt -s nullglob   # skip instead of passing a literal '*' when nothing matches

d0="$1"
if [ -z $d0 ]; then
  echo "no first YYYYMMDD given"
  exit
fi

d1="$2"
if [ -z $d1 ]; then
  d1="$d0"
  echo "no second YYYYMMDD given, using: $d1"
fi

ymd=$d0
while [[ "$ymd" -le "$d1" ]]; do
  echo
  echo "Current date: ${ymd}  [$(date)]"
  year=${ymd:0:4}
  month=${ymd:4:2}
  for gridid in psn25 pss25; do
    for fn in ${grddir}/${gridid}/${year}/${month}/*_${ymd}*.dat; do
      python "$SCRIPT_DIR/apply_gauss_smooth.py" $fn
    done
  done

  # Increment date
  ymd=$(date +'%Y%m%d' -d "$ymd + 1 day")
done
