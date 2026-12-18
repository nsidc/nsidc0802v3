import datetime as dt

import numpy as np
import pytest
import xarray as xr

import make_netcdf
import paths

DATE = dt.date(2024, 1, 1)
XDIM, YDIM = 304, 448


def _write_fake_inputs(data_dir):
    rng = np.random.default_rng(0)
    for chanres in ('h19r06', 'v19r06', 'v22r06', 'h37r06', 'v37r06'):
        for field_type in ('grd', 'cal'):
            tb = rng.uniform(150, 280, (YDIM, XDIM)).astype(np.float32)
            tb[:10, :10] = 0  # missing
            p = paths.tb_path(
                field_type, 'psn25', DATE, chanres, data_dir, make_dir=True
            )
            tb.tofile(p)


@pytest.fixture
def nc_file(tmp_path):
    _write_fake_inputs(tmp_path)
    return make_netcdf.write_netcdf('psn25', DATE, data_dir=tmp_path)


def test_file_name_and_location(nc_file, tmp_path):
    assert (
        nc_file == tmp_path / 'netcdf/psn25/2024/NSIDC0802_TB_PS_N25km_20240101_v3.0.nc'
    )


def test_has_all_ten_tb_variables(nc_file):
    with xr.open_dataset(nc_file) as ds:
        tb_vars = sorted(v for v in ds.data_vars if v.startswith('tb_'))
    assert len(tb_vars) == 10
    assert 'tb_19h' in tb_vars and 'tb_19h_calibrated' in tb_vars


def test_values_roundtrip_within_packing_precision(nc_file, tmp_path):
    original = np.fromfile(
        paths.tb_path('cal', 'psn25', DATE, 'h19r06', tmp_path), dtype=np.float32
    ).reshape(YDIM, XDIM)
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


def test_coordinates_are_cell_centers(nc_file):
    with xr.open_dataset(nc_file) as ds:
        assert ds.x.values[0] == -3850000 + 12500
        assert ds.y.values[0] == 5850000 - 12500
        assert ds.sizes['x'] == XDIM and ds.sizes['y'] == YDIM
        assert str(ds.time.values[0])[:10] == '2024-01-01'


def test_global_attributes_filled_in(nc_file):
    with xr.open_dataset(nc_file) as ds:
        assert ds.attrs['geospatial_bounds_crs'] == 'EPSG:3411'
        assert ds.attrs['time_coverage_start'] == '2024-01-01T00:00:00Z'
        assert 'RUNTIME' not in ds.attrs.values()
        assert ds['crs'].attrs['grid_mapping_name'] == 'polar_stereographic'


def test_missing_input_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        make_netcdf.write_netcdf('psn25', DATE, data_dir=tmp_path)
