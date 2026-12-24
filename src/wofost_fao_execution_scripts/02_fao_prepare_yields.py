from datetime import datetime
from pathlib import Path

import imod

from wofost_fao_calculations.fao import (
    FAO_LGN_CLASSES,
    calculate_fao_yields,
    create_ky_grid,
    create_potential_yield_grid,
    load_transpiration,
    prepare_reference_tpot,
)


def main() -> None:
    start_time = datetime.now()

    startjaar = 2014
    eindjaar = 2025

    path_lgn = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
    )

    path_data = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/02_preprocessed/LHM_4.3.3/metaswap/fao/"
    )

    path_output = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/03_processed/LHM_4.3.3/fao/"
    )

    tpot_files = [
        path_data / f"msw_Tpot/msw_Tpot_{year}.asc"
        for year in range(startjaar, eindjaar + 1)
    ]

    tact_files = [
        path_data / f"msw_Tact/msw_Tact_{year}.asc"
        for year in range(startjaar, eindjaar + 1)
    ]

    # Load land use
    lgn = imod.idf.open(path_lgn)

    # Create FAO crop inputs
    ky = create_ky_grid(lgn)

    yldpot_langjarig = create_potential_yield_grid(lgn)

    tpot_langjarig = prepare_reference_tpot(
        tpot_files,
        lgn,
        FAO_LGN_CLASSES,
    )

    valid_reference_tpot = tpot_langjarig.notnull() & (tpot_langjarig != 0)

    # Load transpiration
    msw_tpot = load_transpiration(tpot_files).where(valid_reference_tpot)

    msw_tact = load_transpiration(tact_files).where(valid_reference_tpot)

    # Calculate yields
    opbrengst = calculate_fao_yields(
        startjaar,
        eindjaar,
        msw_tact,
        msw_tpot,
        tpot_langjarig,
        yldpot_langjarig,
        ky,
    )

    # Write outputs
    for year in opbrengst.year.values:
        imod.idf.write(
            path_output / f"actuele_opbrengst_{year}.idf",
            opbrengst["actueel"].sel(year=year),
        )

        imod.idf.write(
            path_output / f"potentiele_opbrengst_{year}.idf",
            opbrengst["potentieel"].sel(year=year),
        )

        imod.idf.write(
            path_output / f"relatieve_opbrengst_{year}.idf",
            opbrengst["relatief"].sel(year=year),
        )

    print(f"Duration: {datetime.now() - start_time}")


if __name__ == "__main__":
    main()
