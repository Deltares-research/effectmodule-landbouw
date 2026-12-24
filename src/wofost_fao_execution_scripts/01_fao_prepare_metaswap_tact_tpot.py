import os

os.environ["GDAL_PAM_ENABLED"] = "NO"

from pathlib import Path

import xarray as xr

from processing.spatial.regions import (
    create_region_grid,
)
from wofost_fao_calculations.metaswap import aggregate_decade_transpiration


def write_annual_transpiration(
    data: xr.DataArray,
    output_folder: Path,
    variable: str,
    start_year: int,
    end_year: int,
) -> None:
    """Write annual transpiration data to ASCII rasters."""
    for year in range(start_year, end_year + 1):
        output_file = output_folder / f"{variable}_{year}.asc"
        print(f"Writing annual transpiration for year {year} to {output_file}")

        data.sel(year=year).rio.to_raster(
            output_file,
            driver="AAIGrid",
            nodata=-9999,
        )


if __name__ == "__main__":
    startjaar = 2014
    eindjaar = 2025

    var = "msw_Tact"

    folder_data = Path(
        f"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/01_raw/LHM_4.3.3/metaswap/fao/{var}/"
    )
    folder_output = Path(
        f"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/02_preprocessed/LHM_4.3.3/fao/metaswap/{var}/"
    )

    hoofdregio_path = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/04_model_input/static_inputs/"
        "regions/ZW_hoofdregios.shp"
    )

    files = []

    for year in range(startjaar, eindjaar + 1):
        files.extend(sorted(folder_data.glob(f"{var}_{year}????_l1.idf")))

    data_annual = aggregate_decade_transpiration(files)

    region_grid = create_region_grid(
        region_shapefile=hoofdregio_path, like=data_annual.isel(year=0), column=None
    )

    region_mask = region_grid.notnull()

    data_annual = data_annual.where(region_mask)

    write_annual_transpiration(
        data=data_annual,
        output_folder=folder_output,
        variable=var,
        start_year=startjaar,
        end_year=eindjaar,
    )
