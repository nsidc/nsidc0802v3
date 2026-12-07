"""Single source of truth for file and directory locations."""

from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent

# TODO for (DPTP-476): make this user/env specific
DEFAULT_DATA_DIR = Path('/share/apps/nsidc0802/nsidc0802/dev/scotts')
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


def field_abbr(field_type):
    """Map a field type name to its short form; unknown names pass through"""
    return FIELD_ABBR.get(field_type, field_type)


def field_dir(field_type, gridid, date, data_dir=DEFAULT_DATA_DIR, make_dir=False):
    """eg {data_dir}/tb_gw1am2_grd/psn25/2024/03"""
    if data_dir is None:
        data_dir = DEFAULT_DATA_DIR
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


def tb_path(
    field_type, gridid, date, chanres, data_dir=DEFAULT_DATA_DIR, make_dir=False
):
    """eg .../tb_gw1am2_grd/psn25/2024/03/tb_gw1am2_grd_psn25_h19r06_20240315.dat"""
    abbr = field_abbr(field_type)
    fname = f'{DATA_SOURCE}_{abbr}_{gridid}_{chanres}_{date:%Y%m%d}.dat'
    return field_dir(field_type, gridid, date, data_dir, make_dir) / fname


def grid_config_path(gridid):
    return REPO_DIR / f'amsr2l1r_{gridid}_config.yaml'


def gauss_config_path():
    return REPO_DIR / 'gauss_smooth_coefs.yml'


def coef_csv_path(gridid, version=COEF_VERSION):
    # TODO: drop year once coefficient work is done in DPTP-
    return REPO_DIR / f'sfm_coefs_{gridid}_{version}.csv'
