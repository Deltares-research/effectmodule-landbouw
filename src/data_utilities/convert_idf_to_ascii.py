from pathlib import Path

import imod


def convert_idf_to_ascii(
    input_file: Path,
    output_file: Path,
) -> None:
    """Convert an iMOD IDF raster to ESRI ASCII format."""

    # Read IDF
    data = imod.idf.open(input_file)

    # Write ASCII
    data.rio.to_raster(
        output_file,
        driver="AAIGrid",
        nodata=-9999,
    )


def main() -> None:
    input_file = Path(
        # r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data\03_processed\LHM_4.3.3\fao\potentiele_opbrengst_2014.idf"
        # r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\Archive\FAO schades\potentiele_opbrengst_2014.idf"
        # r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/03_processed/LHM_4.3.3/wofost/referentieopbrengst/referentieopbrengst_2014_kgha.idf"
        # r"p:\archivedprojects\11210362-dpzw-basisprognoses\bp-zw-24\postprocessed\REF2028\REF2028a\Gewasopbrengsten\postprocessing_1991_2020\Landbouwschade\referentieopbrengst_REF2028a_2014_kgha.idf"
        # r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/01_raw/LHM_4.3.3/spatial/uopp/UOPP.IDF"
        # r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/03_processed/LHM_4.3.3/wofost/dam_dry/dam_dry_2014_2025_perc.idf"\
        r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/Archive/Data_plausibiliteitscheck2026/03_processed/LHM_4.3.3/wofost/dam_dry/dam_dry_2014_2025_perc.idf"
    )

    output_file = input_file.with_suffix(".asc")
    # output_file = r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/Archive/WOFOST_interim_output_old/referentieopbrengst_REF2028a_2014_kgha.asc"

    convert_idf_to_ascii(
        input_file=input_file,
        output_file=output_file,
    )

    print(f"Created: {output_file}")


if __name__ == "__main__":
    main()
