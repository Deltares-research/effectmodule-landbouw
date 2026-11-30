from pathlib import Path

import imod

from input_processing.combined import (
    combine_drought_only_yields,
    combine_total_yields,
)


import xarray as xr

wofost = xr.DataArray(
    [
        [10.0, 20.0],
        [30.0, 40.0],
    ],
    dims=("time", "x"),
    coords={"time": [2014, 2015]},
)

def main() -> None:
    """Combine WOFOST and FAO yield data into Effectmodule inputs."""

    # Configuration
    start_year = 2014
    end_year = 2015

    lgn_path = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/LGN/LHM_4.3.3/LGN250.IDF"
    )

    wofost_folder = Path("p:/path/to/wofost/processed")

    fao_folder = Path("p:/path/to/fao/processed")

    output_folder = Path("p:/path/to/combined/processed")

    output_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Load land use
    lgn = imod.idf.open(lgn_path)

    for year in range(start_year, end_year + 1):

        # -------------------------
        # Load WOFOST data
        # -------------------------

        wofost_reference_yield = imod.idf.open(
            wofost_folder / f"referentieopbrengst_{year}_kgha.idf"
        )

        wofost_actual_yield = imod.idf.open(
            wofost_folder / f"actuele_opbrengst_{year}_kgha.idf"
        )

        wofost_drought_damage = imod.idf.open(
            wofost_folder / f"dam_dry_{year}_kgha.idf"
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


if __name__ == "__main__":
    main()
