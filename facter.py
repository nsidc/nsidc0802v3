import os
import subprocess
from functools import cache
from pathlib import Path

NSIDC_NFS_SHARE_DIR = os.getenv('NSIDC_NFS_ENV_DIR')


def _get_fact_from_facter(fact: str) -> str:
    result = subprocess.run(
        ['facter', fact],
        capture_output=True,
    )

    if result.returncode != 0:
        raise RuntimeError('Failed to get "{fact}" from `facter`.')

    fact = result.stdout.decode('utf8').strip()

    return fact


@cache
def _env_path_from_facter() -> Path:
    environment = _get_fact_from_facter('environment')

    if environment not in ('dev', 'ci', 'integration', 'qa', 'staging', 'production'):
        raise RuntimeError(
            f'Unexpected environment returned by `facter`: {environment=}'
        )

    env_path = Path(NSIDC_NFS_SHARE_DIR) / environment

    if environment == 'dev':
        env_path = env_path / _get_fact_from_facter('provisioned_by')

    return env_path


NSIDC_NFS_ENV_DIR = _env_path_from_facter()
