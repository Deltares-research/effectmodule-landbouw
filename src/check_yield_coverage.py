from pathlib import Path

import imod
import numpy as np
import xarray as xr


# --------------------------------------------------
# Input files
# --------------------------------------------------

folder = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/04_model_input/LHM_4.3.3/wofost_fao"
)

potential_file = (
    folder / "potentiele_opbrengst_2014_2025_kgha.nc"
)

actual_file = (
    folder / "actuele_opbrengst_2014_2025_kgha.nc"
)

lgn_file = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/01_raw/LHM_4.3.3/"
    "spatial/LGN/LGN250.IDF"
)


# --------------------------------------------------
# Load NetCDF files
# --------------------------------------------------

potential = xr.open_dataarray(potential_file)
actual = xr.open_dataarray(actual_file)

print("Potential yield:")
print(potential)

print("\nActual yield:")
print(actual)


# --------------------------------------------------
# Verify spatial and temporal alignment
# --------------------------------------------------

for coordinate in ["year", "x", "y"]:
    np.testing.assert_array_equal(
        potential[coordinate].values,
        actual[coordinate].values,
        err_msg=f"Coordinates differ: {coordinate}",
    )

print("\nCoordinates match!")


# --------------------------------------------------
# Count valid cells per year
# --------------------------------------------------

valid_potential = potential.notnull()
valid_actual = actual.notnull()

potential_count = valid_potential.sum(
    dim=("y", "x")
).compute()

actual_count = valid_actual.sum(
    dim=("y", "x")
).compute()

# Cells valid in potential but missing in actual
only_potential = (
    valid_potential & ~valid_actual
).sum(
    dim=("y", "x")
).compute()

# Cells valid in actual but missing in potential
only_actual = (
    valid_actual & ~valid_potential
).sum(
    dim=("y", "x")
).compute()


print("\n--- ANNUAL YIELD COVERAGE ---")

for year in potential.year.values:

    print(
        f"{year}: "
        f"potential={potential_count.sel(year=year).item():,}, "
        f"actual={actual_count.sel(year=year).item():,}, "
        f"only potential={only_potential.sel(year=year).item():,}, "
        f"only actual={only_actual.sel(year=year).item():,}"
    )


# --------------------------------------------------
# Grassland-specific comparison (LGN 1)
# --------------------------------------------------

lgn = imod.idf.open(lgn_file).squeeze()

lgn_ext = lgn.sel(
    x=potential.x,
    y=potential.y,
)

grass_mask = lgn_ext == 1

potential_grass = potential.where(grass_mask)
actual_grass = actual.where(grass_mask)

grass_potential_count = potential_grass.notnull().sum(
    dim=("y", "x")
).compute()

grass_actual_count = actual_grass.notnull().sum(
    dim=("y", "x")
).compute()

grass_only_potential = (
    potential_grass.notnull()
    & actual_grass.isnull()
).sum(
    dim=("y", "x")
).compute()

print("\n--- GRASSLAND YIELD COVERAGE ---")

for year in potential.year.values:

    print(
        f"{year}: "
        f"potential={grass_potential_count.sel(year=year).item():,}, "
        f"actual={grass_actual_count.sel(year=year).item():,}, "
        f"only potential={grass_only_potential.sel(year=year).item():,}"
    )