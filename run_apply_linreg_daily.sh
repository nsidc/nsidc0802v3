#!/bin/bash

# run_apply_linreg_daily.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
coef_calc=cold_median

d0="$1"
if [ -z $d0 ]; then
  echo "No first date YYYYMMDD given"
  exit
fi

d1="$2"
if [ -z $d1 ]; then
  d1=$d0
fi

d=$d0
while [[ "$d" -le "$d1" ]]; do

  for gridid in psn25 pss25; do
    # Note: other coeftype values are possible, but in operational use,
    #       we apply the linear regression coefficients to the sfm
    #       (spatial-frequency-matched) TB fields.
    coeftype=sfm
    for chan in h19 v19 v22 h37 v37; do
      python "$SCRIPT_DIR/apply_linreg.py" ${gridid} ${coeftype} ${d} ${chan} ${coef_calc}
    done
  done

  d=$(date +'%Y%m%d' -d "$d + 1 day")
done
