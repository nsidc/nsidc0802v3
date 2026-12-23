"""Check the nc file vs raw binary regression outputs

Note: It is not clear how to get the *exact* conversion from
float32 to packed-int16 implemented by the netCDF4 'encoding' operation.
By inspection, sometimes a value of, say, 248.449993 gets rounded to 249.5
and sometimes a value of 187.45 gets rounded to 187.4.

So, we implement a check here that the TB values -- which are packed in-file
to a precision of 0.1K, do not differ from the raw binary files by more
that 0.0501 K.
"""

import sys

import dateutil.parser
import numpy as np
from netCDF4 import Dataset

bdir = '/share/apps/nsidc0802/nsidc0802'
chans = ['19h', '19v', '22v', '37h', '37v']
chanress = {
    '19h': 'h19r06',
    '19v': 'v19r06',
    '22v': 'v22r06',
    '37h': 'h37r06',
    '37v': 'v37r06',
}

xdims = {
    'psn25': 304,
    'pss25': 316,
}

ydims = {
    'psn25': 448,
    'pss25': 332,
}


def check_nc_reg(date):
    """Check these files"""
    year = date.strftime('%Y')
    ymd = date.strftime('%Y%m%d')

    for gridid in ('psn25', 'pss25'):
        print(f'Working on gridid: {gridid}')
        ncfn = f'{bdir}/dev/scotts/netcdf/{gridid}/{year}/NSIDC0802_TB_PS_{gridid[2].upper()}25km_{ymd}_v3.0.nc'
        try:
            ds = Dataset(ncfn, 'r')
        except FileNotFoundError:
            print(f'No such file: {ncfn}')
            continue

        # check grd
        for chan in chans:
            tbvar = f'tb_{chan}'
            ncarr = np.round(
                np.squeeze(np.asarray(ds.variables[tbvar])).astype(np.float32),
                decimals=1,
            )

            chanres = chanress[chan]

            tbfn = f'{bdir}/regression/regression_{ymd}/tb_gw1am2_grd_{gridid}_{chanres}_{ymd}.dat'
            tbarr = np.fromfile(tbfn, dtype=np.float32).reshape(
                ydims[gridid], xdims[gridid]
            )
            # Here, we check for differences of greater than
            #   0.0501  (in a perfect world, this would be 0.05,
            #   but not sure exactly how netCDF4 is implementing
            #   the packing, so sometimes there are edge case
            #   rounding differences from what we might expect.
            diff = np.abs(tbarr - ncarr)
            try:
                assert np.all(diff < 0.0501)
            except AssertionError:
                print(f'Large difference for {date} {gridid} {chan}')

        # check calibrated
        for chan in chans:
            tbvar = f'tb_{chan}_calibrated'
            ncarr = np.round(
                np.squeeze(np.asarray(ds.variables[tbvar])).astype(np.float32),
                decimals=1,
            )

            chanres = chanress[chan]

            tbfn = f'{bdir}/regression/regression_{ymd}/tb_gw1am2_cal_{gridid}_{chanres}_{ymd}.dat'
            tbarr = np.fromfile(tbfn, dtype=np.float32).reshape(
                ydims[gridid], xdims[gridid]
            )
            diff = np.abs(tbarr - ncarr)
            try:
                assert np.all(diff < 0.0501)
            except AssertionError:
                print(f'Large difference for {date} {gridid} {chan}')


if __name__ == '__main__':
    date = dateutil.parser.parse(sys.argv[1])
    check_nc_reg(date)
