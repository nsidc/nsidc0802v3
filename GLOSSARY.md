
List of abbreviations, terms, and conventions that
may be of use in understanding this code base


Variables that end in an underscore, or underscore_template, are template variables, and have expressions in braces that can be substituted at time-of-use using .format, eg:
  - var_fn_template: '{dirname}/{gridid}_{varname}_{tstamp}.dat'
  -   will expect to have dirname, gridid, varname, and tstamp available when evaluated

Variables that end in "underscore t" are string templates, where the values can be .safe_substitute(), eg:
  -swath_dir_t['jxam2l1r']: Template('/disks/archive/nsidc0743_AMSR2_L1R_swath_tbs/${year}'
  
Variables that end in "underscore d" are dictionaries

abbr: abbreviation  (so meta!)

av: average.  used in naming intermediate files that grid one swath's worth of data

bdir: base directory.  Sometimes, there is a "root or base directory" under which are subdirectories and then file names

bfn: base file name: a file name without the directory (string)

bx: linreg intercept applied to the x-axis data field

by: linreg intercept applied to the y-axis data field

cfn: configuration file name

chan:  TB frequency and polarization, eg:
  - "19H" for 19GHz, Horizontal polarization
  - "37V" for 37GHz, Vertical polarization

  - Note: Different satellites have slightly different frequencies
  -       Because nsidc0802 attempts to match the TBs of the F17-SSMIS
        sensor, the frequency labels use the F17 values, 
          eg, the 23.8GHz channel fills the "22" GHz variable

chanres:  TB channel plus resolution.
  - The L1R swath files contain data values that are re-sampled "as if
    the satellite sensor was receiving data at a different frequency"
  - E.g., the following are all 19H TBs, but at different spatial-resamplings:
   - h19r06
   - h19r10
   - h19r23
   - h19r37

convolved: a data fields resulting from the convolution of a data field and a kernel

ct: count.  used in naming intermediate files that grid one swath's worth of data

date: a datetime.date() object

day: day of a date (string)

df: a Pandas DataFrame

ds: a netCDF4 Dataset

fn: file name, often combined with another string, eg:
  - fn_config:  file name of the configuration file
  - ncfn:  netCDF file name
  - bin_fn:  binary file name (usually refers to a .dat file)

fn_parts:  Used in parsing file names, eg splitting up a base file name into elements by separating on, say, an underscore

glob: refers to variables or strings that are used in glob operations...and have wildcards in them

gridid:  Label for a data grid, eg psn25, psn12, pss25, pss12

grd: gridded.  Refers to TBs directly gridded to (polar stereo) grids from L1R data

ifn: input file name (string)

intermed: intermediate, eg a directory or file name that is needed as part of a computation, but will not end up in any final published data file

interped: a data field with some values that have been interpolated to fill missing values

is_<something>: a boolean mask suitable for indexing numpy arrays that match the <something> condition

jxam2l1r: JAXA AMSR2 L1R.  Used in routines or config files that deal with this type of swath file

kernel: a small grid used to "smooth" a larger grid using 2D-convolution

l1r:  Level 1R, a type of TB swath file/field where the observations have been resampled as if they were observed with a different field of view than the original data

linreg: linear regression.  The linear regression consists of a slope (m) and intercept (b) such that:
  - y = m * x + b

month: month of a date (string)

mx: linreg slope applied to the x-axis data field

my: linreg slope applied to the y-axis data field

nearsie: near-sea-ice-extent.  This is a mask -- calculated separately from NSIDC-0079 data and the land mask --
   - which only includes grid cells that are on-or-within-10-pixels of the sea ice, and more than 3 pixels away from land

ngrid: NSIDC grid.  Some published files use a string such as "EASE2_N25km" for the gridid psn25

ofn: output file name (string)

psn12:  Polar Stereo 12.5km grid, Northern hemisphere

pss12:  Polar Stereo 12.5km grid, Southern hemisphere

psn25:  Polar Stereo 25km grid, Northern hemisphere

pss25:  Polar Stereo 25km grid, Southern hemisphere

rms: Root-mean-square.  The square root of the average of squared-differences between two data fields.  The higher the number, the further apart two data fields' values are from each other.

runtime_info: A dictionary of information available to the program at runtime, eg dependent on the day being processed

sfm: spatial-frequency-matched.  Refers to gridded TB data which had the gaussian smoothing applied to grd fields

siem: sea ice extent mask

sigma:  A coefficient used to indicate how wide the gaussian smoothing is applied

size:  The number of pixels in the the gaussian smoothing kernel

tai93:  A standard "time" convention, usually seconds-since-Jan 1, 1993 00:00:00.  Does not include leap-seconds

tai93_offset:  A correction needed to convert TAI93 to standard datetime dates because of leap seconds

tb: Brightness Temperature

tbx: brightness temperature used on the x-axis

tby: brightness temperature used on the y-axis

tb_gw1am2:  Brightness temperates from JAXA GCOM-W1 AMSR2

year: year of a date (string)

ymd: shorthand for date string of:  YYYYMMDD
