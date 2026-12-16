"""Tests for the linear-regression (calibration) step."""

import datetime as dt

import numpy as np
import pytest

import paths
from apply_linreg import apply_linreg, get_coefs, output_file_name, read_tb_field


def test_get_coefs_pss25_sfm_h19():
    m, b = get_coefs('pss25', 'h19r06', 'sfm', 'cold_median')
    assert m == pytest.approx(0.9622293710708618)
    assert b == pytest.approx(6.1903228759765625)


def test_get_coefs_filters_on_coeftype():
    # grd and sfm rows for the same channel have different coefficients
    assert get_coefs('psn25', 'h19r06', 'grd', 'cold_median') != get_coefs(
        'psn25', 'h19r06', 'sfm', 'cold_median'
    )


def test_get_coefs_m_and_b_come_from_different_columns():
    # the old daily lookup read the same column for both
    m, b = get_coefs('psn25', 'v22r06', 'sfm', 'all_mean')
    assert m != b


@pytest.mark.parametrize('gridid', ['psn25', 'pss25'])
@pytest.mark.parametrize('chanres', ['h19r06', 'v19r06', 'v22r06', 'h37r06', 'v37r06'])
@pytest.mark.parametrize('coeftype', ['grd', 'sfm'])
def test_every_coef_combination_exists(gridid, chanres, coeftype):
    m, b = get_coefs(gridid, chanres, coeftype, 'cold_median')
    # slopes should be close to 1 for an intercalibration
    assert 0.8 < m < 1.2


def test_apply_linreg_math():
    field = np.array([[100.0, 200.0]], dtype=np.float32)
    result = apply_linreg(field, m=2.0, b=1.0)
    np.testing.assert_allclose(result, [[201.0, 401.0]])


def test_apply_linreg_keeps_missing_as_zero():
    field = np.array([[0.0, 200.0]], dtype=np.float32)
    result = apply_linreg(field, m=2.0, b=1.0)
    assert result[0, 0] == 0


def test_output_file_name_sfm_becomes_cal(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'DEFAULT_DATA_DIR', tmp_path)
    fn_info = {
        'gridid': 'psn25',
        'coeftype': 'sfm',
        'date': dt.date(2024, 3, 15),
        'chan': 'h19',
    }
    ofn = output_file_name(fn_info)
    assert ofn.name == 'tb_gw1am2_cal_psn25_h19r06_20240315.dat'
    assert ofn.is_relative_to(tmp_path)


def test_output_file_name_rejects_unknown_coeftype():
    fn_info = {
        'gridid': 'psn25',
        'coeftype': 'cal',
        'date': dt.date(2024, 3, 15),
        'chan': 'h19',
    }
    with pytest.raises(RuntimeError):
        output_file_name(fn_info)


@pytest.mark.parametrize(
    ('gridid', 'shape'), [('psn25', (448, 304)), ('pss25', (332, 316))]
)
def test_read_tb_field_dat_roundtrip(tmp_path, gridid, shape):
    tb = np.arange(shape[0] * shape[1], dtype=np.float32).reshape(shape)
    fn = tmp_path / f'tb_gw1am2_sfm_{gridid}_h19r06_20240315.dat'
    tb.tofile(fn)
    np.testing.assert_array_equal(read_tb_field(fn, 'h19'), tb)
