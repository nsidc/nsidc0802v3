#!/bin/bash

# make_regression_dir.sh
#
# Creates directory of grd, sfm, cal fields for later comparisons (regression tests)

data_dir_root=/share/apps/nsidc0802/nsidc0802/dev/scotts

d0_arg="$1"
if [ -z "$d0_arg" ]; then
  echo "No date (YYYYMMDD) given"
  exit
fi

d0=$(date +'%Y%m%d' -d "$d0_arg")
if [ "$d0" != "$d0_arg" ]; then
  echo "bad date?"
  echo "  arg: $d0_arg"
  echo " date: $d0"
  exit
fi

ymd=$d0
year=${ymd:0:4}
month=${ymd:4:2}

regression_dir=regression_${ymd}
mkdir -p ${regression_dir}

cp -v ${data_dir_root}/tb_gw1am2_*/*/${year}/${month}/*_${ymd}.dat ${regression_dir}

echo "Wrote regression data for ${ymd} to: ${regression_dir}"
