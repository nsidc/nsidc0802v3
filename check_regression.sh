#!/bin/bash

# check_regression.sh
#
# Creates directory of grd, sfm, cal fields comparison to saved files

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

check_dir=${regression_root}/check_${ymd}
mkdir -p ${check_dir}

cp -v ${data_dir_root}/tb_gw1am2_*/*/${year}/${month}/*_${ymd}.dat ${check_dir}

echo "Copied data for ${ymd} to: ${check_dir}"

regression_dir=${regression_root}/regression_${ymd}

cmd="diff -r ${check_dir} ${regression_dir}"
echo $cmd
$cmd
diff_output=$($cmd)

echo "diff_output: ---${diff_output}---"
if [ -z "$diff_output" ]; then
  echo "SUCCESS: No differences between regression and check files"
else
  echo "DIFFERENCES IN 'diff -r'"
  echo "Regression FAILED"
fi
