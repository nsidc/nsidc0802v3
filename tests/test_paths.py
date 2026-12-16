import datetime as dt
from pathlib import Path

import paths
from apply_linreg import get_coefs

DATE = dt.date(2024, 3, 15)


def test_tb_path_layout():
    data_dir = Path('/share/apps/nsidc0802/nsidc0802/dev/scotts')
    assert paths.tb_path('grd', 'psn25', DATE, 'h19r06', data_dir=data_dir) == (
        data_dir / 'tb_gw1am2_grd/psn25/2024/03/tb_gw1am2_grd_psn25_h19r06_20240315.dat'
    )


def test_field_type_aliases():
    assert paths.field_dir('sfmlr', 'pss25', DATE) == paths.field_dir(
        'cal', 'pss25', DATE
    )
    assert paths.field_dir('gridded', 'pss25', DATE) == paths.field_dir(
        'grd', 'pss25', DATE
    )


def test_unknown_field_type_passes_through():
    assert paths.field_dir('intermed', 'psn25', DATE).parts[-4] == 'tb_gw1am2_intermed'


def test_custom_data_dir(tmp_path):
    p = paths.field_dir('grd', 'psn25', DATE, data_dir=tmp_path, make_dir=True)
    assert p.is_dir()
    assert p.is_relative_to(tmp_path)


def test_repo_files_exist():
    assert paths.grid_config_path('psn25').exists()
    assert paths.grid_config_path('pss25').exists()
    assert paths.gauss_config_path().exists()
    assert paths.coef_csv_path('psn25').exists()
    assert paths.coef_csv_path('pss25').exists()


def test_repo_files_load_from_any_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # run from somewhere that isn't the repo
    assert paths.grid_config_path('psn25').exists()
    assert paths.gauss_config_path().exists()
    m, b = get_coefs('psn25', 'h19r06', 'sfm', 'cold_median')
    assert 0.8 < m < 1.2


def _no_override(monkeypatch):
    monkeypatch.delenv('NSIDC0802_DATA_DIR', raising=False)
    monkeypatch.delenv('ENVIRONMENT', raising=False)
    paths.default_data_dir.cache_clear()


def test_default_data_dir_override(tmp_path):
    # conftest already set NSIDC0802_DATA_DIR
    assert paths.default_data_dir() == tmp_path


def test_default_data_dir_dev_uses_provisioned_by(monkeypatch):
    _no_override(monkeypatch)
    facts = {'environment': 'dev', 'provisioned_by': 'rmarowitz'}
    monkeypatch.setattr(paths, '_facter', facts.get)
    assert paths.default_data_dir() == paths.SHARE_DIR / 'dev' / 'rmarowitz'


def test_default_data_dir_production_has_no_user(monkeypatch):
    _no_override(monkeypatch)
    monkeypatch.setattr(paths, '_facter', {'environment': 'production'}.get)
    assert paths.default_data_dir() == paths.SHARE_DIR / 'production'


def test_default_data_dir_without_facter_falls_back_to_login(monkeypatch):
    _no_override(monkeypatch)
    monkeypatch.setattr(paths, '_facter', lambda fact: None)
    monkeypatch.setattr(paths.getpass, 'getuser', lambda: 'someone')
    assert paths.default_data_dir() == paths.SHARE_DIR / 'dev' / 'someone'
