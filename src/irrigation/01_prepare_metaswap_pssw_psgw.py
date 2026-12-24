import os

os.environ["GDAL_PAM_ENABLED"] = "NO"

from pathlib import Path

import xarray as xr

from processing.spatial.regions import (
    create_region_grid,
)
from wofost_fao_calculations.metaswap import aggregate_decade_irrigation


def write_annual_irrigation(
    data: xr.DataArray,
    output_folder: Path,
    variable: str,
    start_year: int,
    end_year: int,
) -> None:
    """Write annual irrigation data to ASCII rasters."""
    for year in range(start_year, end_year + 1):
        output_file = output_folder / f"bdg{variable.capitalize()}_{year}.asc"
        print(f"Writing annual irrigation for year {year} to {output_file}")

        data.sel(year=year).rio.to_raster(
            output_file,
            driver="AAIGrid",
            nodata=-9999,
        )


if __name__ == "__main__":
    startjaar = 2014
    eindjaar = 2025

    var = "psgw"

    folder_data = Path(
        f"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/01_raw/LHM_4.3.3/metaswap/irrigation/bdg{var.capitalize()}/"
    )
    folder_output = Path(
        f"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/02_preprocessed/LHM_4.3.3/metaswap/irrigation/bdg{var.capitalize()}/"
    )

    hoofdregio_path = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/04_model_input/static_inputs/"
        "regions/ZW_hoofdregios.shp"
    )

    files = []

    for year in range(startjaar, eindjaar + 1):
        files.extend(
            sorted(folder_data.glob(f"bdg{var.capitalize()}_{year}????_l1.idf"))
        )

    data_annual = aggregate_decade_irrigation(files)

    region_grid = create_region_grid(
        region_shapefile=hoofdregio_path, like=data_annual.isel(year=0), column=None
    )

    region_mask = region_grid.notnull()

    data_annual = data_annual.where(region_mask)

    write_annual_irrigation(
        data=data_annual,
        output_folder=folder_output,
        variable=var,
        start_year=startjaar,
        end_year=eindjaar,
    )

    # for year in range(startjaar, eindjaar + 1):
    #     pssw = xr.open_dataset(path_data + rf"/{s}/{s}{ens}/Metaswap/bdgPssw.nc")[
    #         "bdgpssw"
    #     ].sel(time=slice(f"01-01-{year}", f"31-12-{year}"))
    #     psgw = xr.open_dataset(path_data + rf"/{s}/{s}{ens}/Metaswap/bdgPsgw.nc")[
    #         "bdgpsgw"
    #     ].sel(time=slice(f"01-01-{year}", f"31-12-{year}"))
    #     F_areaal = imod.rasterio.open(path_areaal)

    #     pssw_year_m = pssw.sum(dim="time")
    #     psgw_year_m = psgw.sum(dim="time")

    #     beregening_m = pssw_year_m + psgw_year_m
    #     beregening_mm = beregening_m * 1000
    #     beregening_mm = grid_vergroten(beregening_mm, voorbeeld_ex)

    #     imod.rasterio.save(
    #         rf"{path_output}/{s}/{s}{ens}/beregening_mm_{year}.asc",
    #         beregening_mm.squeeze("layer").drop("layer"),
    #         nodata=-9999,
    #     )

    #     arbeidskosten = (
    #         beregening_mm * F_arbeidskosten * (F_areaal / 10000)
    #     )  # omzetten m2 naar ha
    #     energiekosten = beregening_mm * F_energiekosten * (F_areaal / 10000)
    #     arbeidskosten = grid_vergroten(arbeidskosten, voorbeeld_ex)
    #     energiekosten = grid_vergroten(energiekosten, voorbeeld_ex)

    #     imod.rasterio.save(
    #         rf"{path_output}/{s}/{s}{ens}/arbeidskosten_{year}.asc",
    #         arbeidskosten.squeeze("layer").drop("layer"),
    #         nodata=-9999,
    #     )
    #     imod.rasterio.save(
    #         rf"{path_output}/{s}/{s}{ens}/energiekosten_{year}.asc",
    #         energiekosten.squeeze("layer").drop("layer"),
    #         nodata=-9999,
    #     )
