# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Climate analysis project for Manaus/AM developed at LabClim (UEA). Processes SAMeT/CPTEC reanalysis data (NetCDF format, 5km × 5km, monthly resolution) to generate temperature maps and animated GIFs of the Manaus urban area.

## Setup

```bash
pip install -r requirements.txt
```

Requires Python 3.9+. Use a virtual environment.

## Running Scripts

```bash
# Generate static maps (TMED, TMAX, TMIN) — saves to output/
python src/final.py

# Generate animated GIF — saves to output/
python src/plot_clima_manaus.py
```

## Architecture

```
data/
  samet/          # NetCDF files (*.nc) — gitignored, not committed
  shapes/         # Shapefile for Manaus urban zones (zonas_manaus.*)
src/
  final.py        # Static maps: time-averaged temperature per variable
  plot_clima_manaus.py  # Animated GIF: frame-per-month for one variable
output/           # Generated images and GIFs — gitignored
```

**Data pipeline (both scripts follow the same pattern):**
1. Load NetCDF via `xarray`, discover the temperature variable dynamically (excludes `time`, `lat`, `lon`, `crs` from `data_vars`)
2. Clip to Manaus bounding box: lat `[-3.25, -2.85]`, lon `[-60.15, -59.80]`
3. Interpolate to fine grid (500×500 for static, 300×300 for GIF) using bilinear interpolation
4. Plot with Cartopy (Mercator projection) + CartoDB basemap via contextily
5. Overlay Manaus shapefile (reprojected to EPSG:3857)

**`final.py`** — iterates all three variables (TMAX, TMIN, TMED), produces one PNG per variable using the full temporal mean.

**`plot_clima_manaus.py`** — processes a single variable (`VAR_ALVO`, default `TMAX`), loops over all time steps, saves frames to `C:/Temp/frames_manaus/` (avoids OneDrive sync conflicts), then compiles into a GIF.

## Key Configuration

To switch the GIF variable, edit `VAR_ALVO` in `src/plot_clima_manaus.py`:
```python
VAR_ALVO = "TMAX"  # or "TMIN" or "TMED"
```

The animated GIF script expects a file named `SAMeT_CPTEC_{VAR_ALVO}_2000_2026.nc`; the static map script expects `SAMeT_CPTEC_{VAR}.nc` (without the year range suffix).

## Important Notes

- `.nc` files are gitignored — do not commit them (large binary files)
- The temp directory `C:/Temp/frames_manaus/` is cleared automatically at the start of each GIF run
- Color scale uses 5th–95th percentile range (`quantile(0.05/0.95)`) for dynamic contrast
