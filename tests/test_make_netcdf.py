import datetime as dt

import numpy as np
import pytest
import xarray as xr

import make_netcdf
import paths
from grid_jaxa_l1r import get_gridinfo

DATE = dt.date(2024, 1, 1)
GRIDS = {
    # gridid: (epsg, grid name in filename, x0, y0)
    'psn25': ('EPSG:3411', 'N25km', -3850000, 5850000),
    'pss25': ('EPSG:3412', 'S25km', -3950000, 4350000),
}


def _dims(gridid):
    _, xdim, ydim, *_ = get_gridinfo(gridid)
    return xdim, ydim


def _write_fake_inputs(data_dir, gridid):
    xdim, ydim = _dims(gridid)
    rng = np.random.default_rng(0)
    for chanres in ('h19r06', 'v19r06', 'v22r06', 'h37r06', 'v37r06'):
        for field_type in ('grd', 'cal'):
            tb = rng.uniform(150, 280, (ydim, xdim)).astype(np.float32)
            tb[:10, :10] = 0  # missing
            p = paths.tb_path(
                field_type, gridid, DATE, chanres, data_dir, make_dir=True
            )
            tb.tofile(p)


@pytest.fixture(params=sorted(GRIDS))
def gridid(request):
    return request.param


@pytest.fixture
def nc_file(tmp_path, gridid):
    _write_fake_inputs(tmp_path, gridid)
    return make_netcdf.write_netcdf(gridid, DATE, data_dir=tmp_path)


def test_file_name_and_location(nc_file, tmp_path, gridid):
    name = GRIDS[gridid][1]
    assert nc_file == (
        tmp_path / f'netcdf/{gridid}/2024/NSIDC0802_TB_PS_{name}_20240101_v3.0.nc'
    )


def test_has_all_ten_tb_variables(nc_file):
    with xr.open_dataset(nc_file) as ds:
        tb_vars = sorted(v for v in ds.data_vars if v.startswith('tb_'))
    assert len(tb_vars) == 10
    assert 'tb_19h' in tb_vars and 'tb_19h_calibrated' in tb_vars


def test_values_roundtrip_within_packing_precision(nc_file, tmp_path, gridid):
    xdim, ydim = _dims(gridid)
    original = np.fromfile(
        paths.tb_path('cal', gridid, DATE, 'h19r06', tmp_path), dtype=np.float32
    ).reshape(ydim, xdim)
    with xr.open_dataset(nc_file) as ds:
        tb = ds['tb_19h_calibrated'].values[0]
    assert np.isnan(tb[0, 0])  # 0 -> fill -> NaN
    np.testing.assert_allclose(tb[20:, 20:], original[20:, 20:], atol=0.05)


def test_packed_as_int16(nc_file):
    with xr.open_dataset(nc_file, mask_and_scale=False) as ds:
        v = ds['tb_37v']
        assert v.dtype == np.int16
        assert v.attrs['scale_factor'] == pytest.approx(0.1)
        assert v.attrs['_FillValue'] == 0
        assert v.attrs['valid_range'].dtype == np.int16


def test_coordinates_have_no_fill_value(nc_file):
    with xr.open_dataset(nc_file, mask_and_scale=False, decode_times=False) as ds:
        for name in ('time', 'x', 'y'):
            assert '_FillValue' not in ds[name].encoding


def test_coordinates_are_cell_centers(nc_file, gridid):
    _, _, x0, y0 = GRIDS[gridid]
    xdim, ydim = _dims(gridid)
    with xr.open_dataset(nc_file) as ds:
        assert ds.x.values[0] == x0 + 12500
        assert ds.y.values[0] == y0 - 12500
        assert ds.sizes['x'] == xdim and ds.sizes['y'] == ydim
        assert str(ds.time.values[0])[:10] == '2024-01-01'


def test_global_attributes_filled_in(nc_file, gridid):
    with xr.open_dataset(nc_file) as ds:
        assert ds.attrs['geospatial_bounds_crs'] == GRIDS[gridid][0]
        assert ds.attrs['time_coverage_start'] == '2024-01-01T00:00:00Z'
        assert 'RUNTIME' not in ds.attrs.values()
        assert ds['crs'].attrs['grid_mapping_name'] == 'polar_stereographic'


def test_hemisphere_specific_attributes():
    template = make_netcdf.load_template()
    nh, sh = template['grids']['psn25'], template['grids']['pss25']
    assert nh['crs']['latitude_of_projection_origin'] == 90.0
    assert sh['crs']['latitude_of_projection_origin'] == -90.0
    assert 'EPSG","3411' in nh['crs']['crs_wkt']
    assert 'EPSG","3412' in sh['crs']['crs_wkt']
    # NH only, per the attributes spreadsheet
    assert nh['crs']['straight_vertical_longitude_from_pole'] == -45.0
    assert sh['crs']['straight_vertical_longitude_from_pole'] == 0.0


def test_missing_input_raises(tmp_path, gridid):
    with pytest.raises(FileNotFoundError):
        make_netcdf.write_netcdf(gridid, DATE, data_dir=tmp_path)
