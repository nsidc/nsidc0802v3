#!/bin/bash

# setup_regression.sh
#
# Creates directory of grd, sfm, cal fields for regression testing

regression_root=/share/apps/nsidc0802/nsidc0802/regression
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

regression_dir=${regression_root}/regression_${ymd}
if [ -d $regression_dir ]; then
  echo "Regression directory already exists.  Not overwriting"
  echo "Manually delete before running this setup script."
  echo "  regression dirname: $regression_dir"
  exit
fi

mkdir -p ${regression_dir}

cp -v ${data_dir_root}/tb_gw1am2_*/*/${year}/${month}/*_${ymd}.dat ${regression_dir}/
if [[ $? -eq 0 ]]; then
  echo "Copied data for ${ymd} to: ${regression_dir}/"
else
  echo "Failed to copy data for ${ymd}"
  if [ -d ${regression_dir} ]; then
    rmdir ${regression_dir}
    echo "  Perhaps that data has not been generated yet?"
    echo "    Suggest:"
    echo "      ./gen_0802.sh $ymd"
  else
    echo "  Perhaps regression dir could not be created?"
    echo "    attempted dir: $regression_dir"
  fi
fi
