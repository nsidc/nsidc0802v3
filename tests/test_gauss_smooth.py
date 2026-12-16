"""Tests for the gaussian smoothing (sfm) step."""

import numpy as np
import pytest

import paths
from apply_gauss_smooth import get_gauss_params, read_config_file
from gauss_smooth import apply_gaussian_kernel, compute_gaussian_kernel


@pytest.mark.parametrize('sigma', [0.22, 0.60, 0.68])
def test_kernel_sums_to_one(sigma):
    kernel = compute_gaussian_kernel(7, sigma)
    assert kernel.shape == (7, 7)
    assert kernel.sum() == pytest.approx(1.0)


def test_kernel_is_symmetric_and_peaks_in_center():
    kernel = compute_gaussian_kernel(7, 0.68)
    np.testing.assert_allclose(kernel, kernel.T)
    np.testing.assert_allclose(kernel, kernel[::-1, ::-1])
    assert kernel.argmax() == np.ravel_multi_index((3, 3), kernel.shape)


def test_sigma_zero_is_identity_kernel():
    kernel = compute_gaussian_kernel(7, 0)
    assert kernel[3, 3] == 1
    assert kernel.sum() == 1


def test_smoothing_a_constant_field_leaves_it_unchanged():
    field = np.full((40, 30), 250.0, dtype=np.float32)
    kernel = compute_gaussian_kernel(7, 0.68)
    result = apply_gaussian_kernel(field, kernel)
    assert result.shape == field.shape
    np.testing.assert_allclose(result, field, rtol=1e-5)


def test_smoothing_fills_an_isolated_missing_pixel():
    field = np.full((40, 30), 250.0, dtype=np.float32)
    field[20, 15] = 0  # 0 means missing
    kernel = compute_gaussian_kernel(7, 0.68)
    result = apply_gaussian_kernel(field, kernel)
    assert result[20, 15] == pytest.approx(250.0, rel=1e-4)


def test_gauss_config_has_every_grid_and_channel():
    config = read_config_file(paths.gauss_config_path())
    for gridid in ('psn25', 'pss25'):
        for chan in ('h19', 'v19', 'v22', 'h37', 'v37'):
            size, sigma = get_gauss_params(gridid, chan, config)
            assert size == 7
            assert 0 < sigma < 1
