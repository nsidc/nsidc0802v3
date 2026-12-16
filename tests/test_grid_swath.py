"""Tests for drop-in-the-bucket gridding."""

import numpy as np
import pyproj

from grid_jaxa_l1r import get_gridinfo, grid_swath_data_ditb


def _cell_center_latlon(gridid, i, j):
    epsg, _, _, res, x0, y0, *_ = get_gridinfo(gridid)
    to_ll = pyproj.Transformer.from_crs(epsg, 'epsg:4326')
    x = x0 + (i + 0.5) * res
    y = y0 - (j + 0.5) * res
    lat, lon = to_ll.transform(x, y)
    return lat, lon


def test_two_obs_in_one_cell_are_averaged():
    lat, lon = _cell_center_latlon('psn25', 150, 200)
    lats = np.array([lat, lat])
    lons = np.array([lon, lon])
    vals = np.array([200.0, 210.0])

    avg, cnt = grid_swath_data_ditb(vals, lons, lats, 'psn25')

    assert avg.shape == (448, 304)
    assert cnt[200, 150] == 2
    assert avg[200, 150] == 205.0
    assert cnt.sum() == 2


def test_out_of_hemisphere_obs_are_dropped():
    lats = np.array([-70.0])  # southern point on the north grid
    lons = np.array([0.0])
    avg, cnt = grid_swath_data_ditb(np.array([200.0]), lons, lats, 'psn25')
    assert cnt.sum() == 0
