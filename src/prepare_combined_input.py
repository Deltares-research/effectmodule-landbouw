from pathlib import Path

import imod
import xarray as xr

from input_processing.combined import (
    combine_drought_only_yields,
    combine_total_yields,
)


def main() -> None:
    """Combine WOFOST and FAO yield data into Effectmodule inputs."""

    # Configuration
    start_year = 2014
    end_year = 2015

    lgn_path = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
    )

    wofost_folder = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/03_processed/LHM_4.3.3/wofost"
    )

    fao_folder = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/03_processed/LHM_4.3.3/fao"
    )

    output_folder = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/04_model_input/LHM_4.3.3/wofost_fao"
    )

    output_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Load land use
    lgn = imod.idf.open(lgn_path)

    potential_yields = []
    actual_yields = []
    drought_yields_period = []

    for year in range(start_year, end_year + 1):

        print(f"Working on year {year}")
        # -------------------------
        # Load WOFOST data
        # -------------------------

        wofost_reference_yield = imod.idf.open(
            wofost_folder / f"referentieopbrengst/referentieopbrengst_{year}_kgha.idf"
        )

        wofost_actual_yield = imod.idf.open(
            wofost_folder / f"actuele_opbrengst/actuele_opbrengst_{year}_kgha.idf"
        )

        wofost_drought_damage = imod.idf.open(
            wofost_folder / f"dam_dry/dam_dry_{year}_kgha.idf"
        )

        # -------------------------
        # Load FAO data
        # -------------------------

        fao_potential_yield = imod.idf.open(
            fao_folder / f"potentiele_opbrengst_{year}.idf"
        )

        fao_actual_yield = imod.idf.open(fao_folder / f"actuele_opbrengst_{year}.idf")

        # -------------------------
        # Combine total yields
        # -------------------------

        total_yields = combine_total_yields(
            wofost_reference_yield=wofost_reference_yield,
            wofost_actual_yield=wofost_actual_yield,
            fao_potential_yield=fao_potential_yield,
            fao_actual_yield=fao_actual_yield,
            lgn=lgn,
        )

        # -------------------------
        # Combine drought-only yields
        # -------------------------

        drought_yields = combine_drought_only_yields(
            wofost_reference_yield=wofost_reference_yield,
            wofost_drought_damage=wofost_drought_damage,
            fao_potential_yield=fao_potential_yield,
            fao_actual_yield=fao_actual_yield,
            lgn=lgn,
        )


        potential_yields.append(total_yields["potential_yield"])
        actual_yields.append(total_yields["actual_yield"])
        drought_yields_period.append(drought_yields["actual_yield"])

        # -------------------------
        # Write outputs
        # -------------------------

        imod.idf.write(
            output_folder / f"potentiele_opbrengst_{year}_kgha.idf",
            total_yields["potential_yield"],
        )

        imod.idf.write(
            output_folder / f"actuele_opbrengst_{year}_kgha.idf",
            total_yields["actual_yield"],
        )

        imod.idf.write(
            output_folder / f"actuele_opbrengst_droog_{year}_kgha.idf",
            drought_yields["actual_yield"],
        )

    # -------------------------
    # Calculate period averages
    # -------------------------

    potential_mean = xr.concat(
        potential_yields,
        dim="year",
    ).mean(dim="year", skipna=True)

    actual_mean = xr.concat(
        actual_yields,
        dim="year",
    ).mean(dim="year", skipna=True)

    drought_mean = xr.concat(
        drought_yields_period,
        dim="year",
    ).mean(dim="year", skipna=True)

    # -------------------------
    # Write period averages
    # -------------------------

    period = f"{start_year}_{end_year}"

    imod.idf.write(
        output_folder / f"potentiele_opbrengst_{period}_kgha.idf",
        potential_mean,
    )

    imod.idf.write(
        output_folder / f"actuele_opbrengst_{period}_kgha.idf",
        actual_mean,
    )

    imod.idf.write(
        output_folder / f"actuele_opbrengst_droog_{period}_kgha.idf",
        drought_mean,
    )

    potential_mean.to_netcdf(output_folder / f"potentiele_opbrengst_{period}_kgha.nc")
    actual_mean.to_netcdf(output_folder / f"actuele_opbrengst_{period}_kgha.nc")
    drought_mean.to_netcdf(output_folder / f"actuele_opbrengst_droog_{period}_kgha.nc")

    print(f"Period averages written as NetCDF for {period}")

if __name__ == "__main__":
    main()
