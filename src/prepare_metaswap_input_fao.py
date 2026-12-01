import os

os.environ["GDAL_PAM_ENABLED"] = "NO"

from pathlib import Path

import xarray as xr

from input_processing.metaswap import aggregate_decade_transpiration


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
        f"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/02_preprocessed/LHM_4.3.3/metaswap/fao/{var}/"
    )

    files = []

    for year in range(startjaar, eindjaar + 1):
        files.extend(sorted(folder_data.glob(f"{var}_{year}????_l1.idf")))

    data_annual = aggregate_decade_transpiration(files)

    write_annual_transpiration(
        data=data_annual,
        output_folder=folder_output,
        variable=var,
        start_year=startjaar,
        end_year=eindjaar,
    )
