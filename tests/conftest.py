import pytest

import paths


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    """Point every test's default data dir at a temp dir."""
    monkeypatch.setenv('NSIDC0802_DATA_DIR', str(tmp_path))
    paths.default_data_dir.cache_clear()
    yield tmp_path
    paths.default_data_dir.cache_clear()
