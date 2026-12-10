from pathlib import Path

import imod
import xarray as xr


start_year = 2014
end_year = 2025

years = range(start_year, end_year + 1)

path_lgn = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
)

path_data = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/03_processed/LHM_4.3.3/wofost/dam_dry"
)

# Load land use
lgn = imod.idf.open(path_lgn)

# Collect annual grassland rasters
grassland_yearly = []

for year in years:

    path_to_data = (
        path_data / f"dam_dry_{year}_kgha.idf"
    )

    # Load annual drought damage
    data = imod.idf.open(path_to_data).squeeze()

    # Align LGN to the WOFOST grid
    lgn_ext = lgn.sel(
        x=data.x,
        y=data.y,
    )

    # Select grassland (LGN 1)
    grassland = data.where(lgn_ext == 1)

    # Add year dimension
    grassland = grassland.expand_dims(year=[year])

    # Store annual raster
    grassland_yearly.append(grassland)

    print(f"Processed year {year}")

# Combine all years
grassland_all_years = xr.concat(
    grassland_yearly,
    dim="year",
)

# Cell area in hectares
cell_area_ha = abs(
    float(grassland_all_years.dx)
    * float(grassland_all_years.dy)
) / 10_000

# Calculate total annual drought damage (kg)
yearly_total = (
    grassland_all_years * cell_area_ha
).sum(
    dim=("y", "x"),
    skipna=True,
)

yearly_total = yearly_total.compute()

for year, value in zip(
    yearly_total.year.values,
    yearly_total.values,
):
    print(
        f"{year}: {value / 1e6:,.2f} million kg"
    )

yearly_mean = grassland_all_years.mean(
    dim=("y", "x"),
    skipna=True,
)

yearly_mean = yearly_mean.compute()

for year, value in zip(
    yearly_mean.year.values,
    yearly_mean.values,
):
    print(f"{year}: {value:,.2f} kg/ha")