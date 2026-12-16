#!/bin/bash
#
# renew_regression_intermed.sh
#
# This regenerates the data for the given date
#   and then runs the regression test.
# Note: this version pre-deletes any intermediate
#   files, so all files are generated anew.

regression_root=/share/apps/nsidc0802/nsidc0802/regression
data_dir_root=/share/apps/nsidc0802/nsidc0802/dev/scotts

ymd="$1"
if [ -z "$ymd" ]; then
  echo "No date given (YYYYMMDD)"
  exit
fi

year=${ymd:0:4}
month=${ymd:4:2}

check_dir=${regression_root}/check_${ymd}
rm -rf ${check_dir}

# Remove the existing files
for field in grd sfm cal; do
  for gridid in psn25 pss25; do
    rm -v ${data_dir_root}/tb_gw1am2_${field}/${gridid}/${year}/${month}/tb_gw1am2_${field}_${gridid}_*${ymd}*
  done
done

# This version removes the intermediate files too.
echo "Removing intermediate files..."
for gridid in psn25 pss25; do
  rm -f ${data_dir_root}/tb_gw1am2_intermed/${gridid}/${year}/${month}/${gridid}_h19r06_av_${ymd}*.dat
done

# Re-generate the files
./gen_0802.sh $ymd

# Copy the newly created files to the check directory
mkdir -p ${check_dir}
cp -v ${data_dir_root}/tb_gw1am2_*/*/${year}/${month}/tb_gw1am2_*_*_*${ymd}* ${check_dir}/

# Run the regression
./check_regression.sh ${ymd}
