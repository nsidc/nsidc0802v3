"""Write the daily NSIDC-0802 v3 NetCDF file from the grd and cal .dat fields.

Usage:
    python make_netcdf.py <gridid> <YYYYMMDD>
  eg
    python make_netcdf.py psn25 20240101
"""

import datetime as dt
import subprocess
import sys

import numpy as np
import xarray as xr
import yaml

import paths
from grid_jaxa_l1r import get_gridinfo

TEMPLATE_PATH = paths.REPO_DIR / 'netcdf_template.yaml'
REPO_URL = 'https://github.com/nsidc/nsidc0802v3'


def load_template(path=TEMPLATE_PATH):
    with open(path) as f:
        return yaml.safe_load(f)


def read_dat(path, xdim, ydim):
    """Read a .dat TB field; 0 (missing) becomes NaN so it is written as _FillValue"""
    tb = np.fromfile(path, dtype=np.float32).reshape(ydim, xdim)
    return np.where(tb == 0, np.nan, tb)


def software_version():
    """git describe of the repo, or 'unknown' if not a git checkout"""
    try:
        result = subprocess.run(
            ['git', 'describe', '--tags', '--always', '--dirty'],
            cwd=paths.REPO_DIR,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return 'unknown'
    return result.stdout.strip() or 'unknown'


def tb_variables(template):
    """Yield (varname, field_type, chanres, attrs) for each TB variable"""
    defaults = template['tb_defaults']['attributes']
    for info in template['channels'].values():
        for field_type in ('cal', 'grd'):
            if field_type == 'cal':
                varname = f'tb_{info["chan_label"].lower()}_calibrated'
                long_name = f'TB {info["chan_label"]}, calibrated to DMSP-F17 SSMIS'
                comment = template['comments']['calibrated']
            else:
                varname = f'tb_{info["chan_label"].lower()}'
                long_name = f'TB {info["chan_label"]}, resampled to {info["res_label"]}'
                comment = template['comments']['gridded'].format(**info)
            attrs = {'long_name': long_name, **defaults, 'comment': comment}
            # valid_range and flag_values are in packed units, so match the int16 type
            attrs['valid_range'] = np.array(attrs['valid_range'], dtype=np.int16)
            attrs['flag_values'] = np.int16(attrs['flag_values'])
            yield varname, field_type, info['chanres'], attrs


def build_dataset(gridid, date, data_dir=None, template=None):
    """Assemble the xarray Dataset (does not write it)"""
    template = template or load_template()
    grid_t = template['grids'][gridid]
    _, xdim, ydim, res, x0, y0, _, _ = get_gridinfo(gridid)

    # Cell centers
    x = x0 + res * (np.arange(xdim) + 0.5)
    y = y0 - res * (np.arange(ydim) + 0.5)
    start = dt.datetime(date.year, date.month, date.day)
    days = (start - dt.datetime(1970, 1, 1)).days

    ds = xr.Dataset(
        coords={
            'time': ('time', np.array([days], dtype=np.float64), template['time']),
            'y': ('y', y, template['y']),
            'x': ('x', x, template['x']),
        }
    )
    ds['crs'] = xr.DataArray(np.array(b'', dtype='S1'), attrs=grid_t['crs'])

    # Coordinate variables must not have a _FillValue (CF)
    encoding = {name: {'_FillValue': None} for name in ('time', 'y', 'x')}
    input_files = []
    for varname, field_type, chanres, attrs in tb_variables(template):
        path = paths.tb_path(field_type, gridid, date, chanres, data_dir)
        if not path.exists():
            raise FileNotFoundError(f'Missing input for {varname}: {path}')
        input_files.append(path.name)
        data = read_dat(path, xdim, ydim)[np.newaxis, :, :]
        ds[varname] = xr.DataArray(data, dims=('time', 'y', 'x'), attrs=attrs)
        encoding[varname] = dict(template['tb_defaults']['encoding'])

    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    end = start + dt.timedelta(days=1) - dt.timedelta(seconds=1)
    ds.attrs = {
        **template['global_attributes'],
        **grid_t['global_attributes'],
        'software_version_id': software_version(),
        'software_repository': REPO_URL,
        'time_coverage_start': f'{start:%Y-%m-%dT%H:%M:%SZ}',
        'time_coverage_end': f'{end:%Y-%m-%dT%H:%M:%SZ}',
        'date_created': now,
        'date_modified': now,
    }
    for i, name in enumerate(input_files, start=1):
        ds.attrs[f'input_file{i}'] = name

    return ds, encoding


def write_netcdf(gridid, date, data_dir=None, out_path=None):
    ds, encoding = build_dataset(gridid, date, data_dir)
    out_path = out_path or paths.netcdf_path(gridid, date, data_dir, make_dir=True)
    ds.to_netcdf(out_path, encoding=encoding, format='NETCDF4')
    print(f'Wrote: {out_path}')
    return out_path


if __name__ == '__main__':
    gridid = sys.argv[1]
    date = dt.datetime.strptime(sys.argv[2], '%Y%m%d').date()
    write_netcdf(gridid, date)
