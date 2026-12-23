<p align="center">
  <img alt="NSIDC logo" src="https://nsidc.org/themes/custom/nsidc/logo.svg" width="150" />
</p>


# NSIDC 0802v3

Convert JAXA AMSR2 L1R swath brightness temperature data to NSIDC polar stereo grids
for use in sea ice concentration calculations.

## Level of Support

* This repository is fully supported by NSIDC. If you discover any problems or bugs,
  please submit an Issue. If you would like to contribute to this repository, you may fork
  the repository and submit a pull request.
* This repository is not actively supported by NSIDC but we welcome issue submissions and
  pull requests in order to foster community contribution.

See the [LICENSE](LICENSE) for details on permissions and warranties. Please contact
nsidc@nsidc.org for more information.


## Requirements

* An NSIDC VM with access to:
  * the JAXA AMSR2 L1R swath files in /disks/archive/nsidc0743_AMSR2_L1R_swath_tbs/
  * nusnow share area for output
* conda (or mamba)


## Installation

Create and activate the conda environment:

```bash
conda env create -f environment.yml
conda activate nsidc0802v3
```

If modifying the repository, CircleCI will run pre-commit checks.  This can be installed locally:

Install pre-commit: `pre-commit install`

Initial pre-commit run: `pre-commit run --all-files`

Once installed every time you do a git commit it will check the files you have changed.


## Usage

Note: These instructions are under active revision and subject to change without notice.

A single script generates all intermediate and final 0802 files for a date:

```bash
./gen_0802.sh 20240315
```

Or for a range of dates:

```bash
./gen_0802.sh 20240315 20240320
```

The scripts can be run from any directory.

### Output location

Output goes to a data directory chosen automatically:

| Where it runs | Data directory |
|---|---|
| Dev VM | `/share/apps/nsidc0802/nsidc0802/dev/<user who provisioned the VM>` |
| Production VM | `/share/apps/nsidc0802/nsidc0802/production` |
| Elsewhere (no `facter`) | `/share/apps/nsidc0802/nsidc0802/dev/<login name>` |

To write somewhere else, set `NSIDC0802_DATA_DIR`:

```bash
NSIDC0802_DATA_DIR=/path/to/somewhere ./gen_0802.sh 20240315
```

Under the data directory:

| Directory | Contents |
|---|---|
| `tb_gw1am2_intermed/` | per-swath gridded averages and counts (intermediate) |
| `tb_gw1am2_grd/` | daily gridded TB fields |
| `tb_gw1am2_sfm/` | spatial-frequency-matched (smoothed) TB fields (intermediate) |
| `tb_gw1am2_cal/` | calibrated TB fields |
| `netcdf/` | final NetCDF files, eg `netcdf/psn25/2024/NSIDC0802_TB_PS_N25km_20240315_v3.0.nc` |

### Steps

`gen_0802.sh` runs these steps for each date:

1. Create the gridded L1R fields (`grd`), one command per hemisphere:

   ```bash
   python gen_ps_grid.py psn25 20240315
   python gen_ps_grid.py pss25 20240315
   ```

2. Create the spatial-frequency-matched (`sfm`) fields for both hemispheres:

   ```bash
   ./run_apply_smoothing.sh 20240315
   ```

3. Create the calibrated (`cal`) fields by applying the linear regression to the `sfm`
   fields, for both hemispheres:

   ```bash
   ./run_apply_linreg_daily.sh 20240315
   ```

4. Write the NetCDF file from the `grd` and `cal` fields (northern hemisphere only, for now):

   ```bash
   python make_netcdf.py psn25 20240315
   ```

   NetCDF attributes come from `netcdf_template.yaml`.

Each step needs the previous step's output for the same date and both hemispheres.


## Testing

# Unit tests

Run the unit tests from the repo root directory:

`pytest`

The tests use a temporary data directory and never touch `/share/apps`.


# Regression tests

Rudimentary regression tests have been set up.  Run from the repo root directory.

1. Set up regression test files for a day by running:

`./setup_regression.sh <date>`

eg

`./setup_regression.sh 20240315`

2. Check existing files for a day by running:

`./check_regression.sh <date>`

eg

`./check_regression.sh 20240315`

3. You can re-generate the files -- except for the intermediate files generated from each L1R swath files -- for a given day and run the regression tests with:

`./renew_regression.sh <date>`

eg

`./renew_regression.sh 20240315`

4. You can re-generate all the files -- including the intermediate files -- for a given day and run the regression tests with:

`./renew_regression_intermed.sh <date>`

eg

`./renew_regression_intermed.sh 20240315`

Another regression test of the netCDF files which compares the fields in the netCDF files to the raw tb fields in the regression directory can be run with:

`python check_regression_nc.py 20240315`


## Troubleshooting

**`Could not parse_tb_fname(): .../*_20240315*.dat`**
The smoothing step found no `grd` files for that date. Check that `gen_ps_grid.py` ran
for both `psn25` and `pss25` (or use `gen_0802.sh`, which does both).

**`No such input file name: .../tb_gw1am2_sfm/...`**
The calibration step can't find the smoothed fields; the smoothing step didn't run or
failed for that date. Scroll back to its output.

**`Missing input for tb_...` from `make_netcdf.py`**
One of the `grd` or `cal` fields for that date is missing. Rerun `gen_0802.sh` for the date.

**Output is going to the wrong directory**
Check what the code thinks the data directory is:

```bash
python -c 'import paths; print(paths.default_data_dir())'
```

and whether `NSIDC0802_DATA_DIR` or `ENVIRONMENT` is set in your shell.


## Credit

This content was developed by the National Snow and Ice Data Center with funding from
multiple sources.
