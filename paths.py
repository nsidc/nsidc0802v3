"""Single source of truth for file and directory locations."""

import getpass
import os
import subprocess
from functools import cache
from pathlib import Path

SHARE_DIR = Path('/share/apps/nsidc0802/nsidc0802')
REPO_DIR = Path(__file__).resolve().parent
# ENV_DIR_NAMES = {'production': 'prod'}
DATA_SOURCE = 'tb_gw1am2'
COEF_VERSION = 'v01'

FIELD_ABBR = {
    'raw_gridded': 'grd',
    'gridded': 'grd',
    'grd': 'grd',
    'spatial_frequency_matched': 'sfm',
    'sfm': 'sfm',
    'calibrated': 'cal',
    'cal': 'cal',
    'sfmlr': 'cal',
}


@cache
def default_data_dir():
    """NSIDC0802_DATA_DIR if set, otherwise derived from the VM's environment."""
    if override := os.getenv('NSIDC0802_DATA_DIR'):
        return Path(override)

    env = os.getenv('ENVIRONMENT') or _facter('environment') or 'dev'
    data_dir = SHARE_DIR / env
    # data_dir = SHARE_DIR / ENV_DIR_NAMES.get(env, env)
    if env == 'dev':
        data_dir /= _facter('provisioned_by') or getpass.getuser()
    return data_dir


def field_abbr(field_type):
    """Map a field type name to its short form; unknown names pass through"""
    return FIELD_ABBR.get(field_type, field_type)


def field_dir(field_type, gridid, date, data_dir=None, make_dir=False):
    """eg {data_dir}/tb_gw1am2_grd/psn25/2024/03"""
    if data_dir is None:
        data_dir = default_data_dir()
    d = (
        Path(data_dir)
        / f'{DATA_SOURCE}_{field_abbr(field_type)}'
        / gridid
        / f'{date:%Y}'
        / f'{date:%m}'
    )
    if make_dir:
        d.mkdir(parents=True, exist_ok=True)
    return d


def tb_path(field_type, gridid, date, chanres, data_dir=None, make_dir=False):
    """eg .../tb_gw1am2_grd/psn25/2024/03/tb_gw1am2_grd_psn25_h19r06_20240315.dat"""
    abbr = field_abbr(field_type)
    fname = f'{DATA_SOURCE}_{abbr}_{gridid}_{chanres}_{date:%Y%m%d}.dat'
    return field_dir(field_type, gridid, date, data_dir, make_dir) / fname


def grid_config_path(gridid):
    return REPO_DIR / f'amsr2l1r_{gridid}_config.yaml'


def gauss_config_path():
    return REPO_DIR / 'gauss_smooth_coefs.yml'


def coef_csv_path(gridid, version=COEF_VERSION):
    return REPO_DIR / f'sfm_coefs_{gridid}_{version}.csv'


def _facter(fact):
    try:
        result = subprocess.run(['facter', fact], capture_output=True, text=True)
    except FileNotFoundError:  # not on an NSIDC VM
        return None
    return result.stdout.strip() if result.returncode == 0 else None


NETCDF_GRIDNAME = {'psn25': 'N25km', 'pss25': 'S25km'}


def netcdf_path(gridid, date, data_dir=None, make_dir=False):
    """eg {data_dir}/netcdf/psn25/2024/NSIDC0802_TB_PS_N25km_20240101_v3.0.nc"""
    if data_dir is None:
        data_dir = default_data_dir()
    d = Path(data_dir) / 'netcdf' / gridid / f'{date:%Y}'
    if make_dir:
        d.mkdir(parents=True, exist_ok=True)
    return d / f'NSIDC0802_TB_PS_{NETCDF_GRIDNAME[gridid]}_{date:%Y%m%d}_v3.0.nc'
