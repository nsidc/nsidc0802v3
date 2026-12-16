"""Tests for filename parsing helpers."""

import pytest

from apply_gauss_smooth import parse_tb_fname
from apply_linreg import get_chanres


def test_parse_tb_fname():
    info = parse_tb_fname('tb_gw1am2_grd_psn25_h19r06_20240315.dat')
    assert info == {
        'src': 'grd',
        'gridid': 'psn25',
        'chan': 'h19',
        'res': 'r06',
        'ymd': '20240315',
    }


def test_parse_tb_fname_with_directory():
    info = parse_tb_fname('/some/dir/tb_gw1am2_sfm_pss25_v37r06_20240316.dat')
    assert info['src'] == 'sfm'
    assert info['gridid'] == 'pss25'
    assert info['chan'] == 'v37'


def test_parse_tb_fname_bad_name():
    with pytest.raises(RuntimeError):
        parse_tb_fname('*_20240316*.dat')


@pytest.mark.parametrize(
    ('chanstr', 'expected'),
    [
        ('h19', 'h19r06'),
        ('v37', 'v37r06'),
        ('h19r06', 'h19r06'),
    ],
)
def test_get_chanres(chanstr, expected):
    assert get_chanres(chanstr) == expected
