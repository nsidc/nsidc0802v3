"""Tests for the L1R gridding helpers."""

import datetime as dt

import numpy as np
import pytest

from grid_jaxa_l1r import (
    REF_DATETIME,
    convert_tai93_time,
    get_gridinfo,
    parse_gw1am2_timestamp,
    parse_jxam2l1r_filename,
)


def test_parse_gw1am2_timestamp():
    assert parse_gw1am2_timestamp('202403022338') == dt.datetime(2024, 3, 2, 23, 38)


def test_parse_gw1am2_timestamp_bad():
    with pytest.raises(ValueError):
        parse_gw1am2_timestamp('2024xx022338')


def test_parse_jxam2l1r_filename_standard():
    parts = parse_jxam2l1r_filename('/x/GW1AM2_202403022338_178D_L1SGRTBR_2220220.h5')
    assert parts['is_standard']
    assert parts['is_h5file']
    assert parts['product_name'] == 'GW1AM2'
    assert parts['product_version'] == '2220220'
    assert parts['timestamp_start'] == dt.datetime(2024, 3, 2, 23, 38)


def test_parse_jxam2l1r_filename_not_h5():
    parts = parse_jxam2l1r_filename('GW1AM2_202403022338_178D_L1SGRTBR_2220220.nc')
    assert not parts['is_standard']


@pytest.mark.parametrize(
    ('gridid', 'epsg', 'xdim', 'ydim'),
    [('psn25', 'epsg:3411', 304, 448), ('pss25', 'epsg:3412', 316, 332)],
)
def test_get_gridinfo(gridid, epsg, xdim, ydim):
    g_epsg, g_xdim, g_ydim, res, *_ = get_gridinfo(gridid)
    assert (g_epsg, g_xdim, g_ydim, res) == (epsg, xdim, ydim, 25000.0)


def test_get_gridinfo_unknown():
    with pytest.raises(ValueError):
        get_gridinfo('nope')


LEAP_SECOND_BUG = (
    'convert_tai93_time: sub_10 uses the same range as sub_09, so 2015-07..2016-12 '
    'gets -10 and everything after 2017-01-01 gets -8 (should be -10). TODO(DPTP-XXX)'
)


def _tai93(utc_datetime, leap_seconds):
    """TAI93 seconds for a UTC time, given leap seconds added since 1993-01-01"""
    return (utc_datetime - REF_DATETIME).total_seconds() + leap_seconds


@pytest.mark.parametrize(
    ('utc', 'leap_seconds'),
    [
        (dt.datetime(2014, 6, 1), 8),  # after the 2012-07 leap second
        pytest.param(
            dt.datetime(2016, 6, 1),
            9,  # after the 2015-07 leap second
            marks=pytest.mark.xfail(strict=True, reason=LEAP_SECOND_BUG),
        ),
        pytest.param(
            dt.datetime(2024, 3, 15),
            10,  # after the 2017-01 leap second
            marks=pytest.mark.xfail(strict=True, reason=LEAP_SECOND_BUG),
        ),
    ],
)
def test_convert_tai93_time(utc, leap_seconds):
    tai = np.array([_tai93(utc, leap_seconds)])
    expected = (utc - REF_DATETIME).total_seconds()
    assert convert_tai93_time(tai)[0] == expected
