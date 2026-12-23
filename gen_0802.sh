#!/bin/bash
#
# gen_0802.sh
#
# Usage:
#   ./gen_0802.sh <date> [<end_date>]
#
# eg
#
#   ./gen_0802.sh 20240910            (generates files for 9/10/2024)
#   ./gen_0802.sh 20240910 20240911   (generates files for 9/10/2024 through 9/11/2024)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

d0="$1"
if [ -z "$d0" ]; then
  echo "No YYYYMMDD given"
  exit
fi

d1="$2"
if [ -z "$d1" ]; then
  d1=$d0
fi

ymd=$d0
while [ "$ymd" -le "$d1" ]; do

  # Create the grd fields
  for gridid in psn25 pss25; do
    python "$SCRIPT_DIR/gen_ps_grid.py" $gridid $ymd
  done

  # Create sfm fields
  "$SCRIPT_DIR/run_apply_smoothing.sh" $ymd

  # Create cal fields
  "$SCRIPT_DIR/run_apply_linreg_daily.sh" $ymd

  # Create netcdf output
  for gridid in psn25 pss25; do
    python "$SCRIPT_DIR/make_netcdf.py" $gridid $ymd
  done

  ymd=$(date +'%Y%m%d' -d "$ymd + 1 day")
done
