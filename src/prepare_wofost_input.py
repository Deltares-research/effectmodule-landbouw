from pathlib import Path

import imod
import numpy as np
import xarray as xr

from input_processing.wofost import (
    DAMAGE_TERMS,
    EXTENDED_DAMAGE_TERMS,
    GRASS_STUBBLE_KG_HA,
    add_direct_and_wet_damage,
    calculate_all_damage_kg_ha,
    calculate_damage_fractions,
    combine_outputs_by_crop,
    convert_dry_matter_yields,
    correct_grass_yield,
    load_wofost_data,
    prepare_annual_outputs_by_year,
    select_annual_outputs,
    set_annual_maximum_yields,
    sum_outputs_over_time,
)


def write_annual_idfs(
    data: xr.DataArray,
    output_folder: Path,
    name: str,
    start_year: int,
    end_year: int,
    unit: str,
) -> None:
    """Write one IDF file per year."""
    for year in range(start_year, end_year + 1):
        imod.idf.write(
            output_folder / f"{name}_{year}_{unit}.idf",
            data.sel(time=year),
        )


def main() -> None:
    """Prepare WOFOST yield inputs for the Effectmodule Landbouw."""

    startjaar = 2014
    eindjaar = 2015

    dry_matter_fractions_potato = 0.23
    dry_matter_fractions_beet = 0.245
    dry_matter_fractions_wheat = 0.85

    # Dry-matter fractions for WOFOST crops
    # Replace with verified crop-specific values before production use.
    dry_matter_fractions = {
        3: dry_matter_fractions_potato,
        4: dry_matter_fractions_beet,
        5: dry_matter_fractions_wheat,
    }

    path_data = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/01_raw/LHM_4.3.3/metaswap/wofost/")

    path_lgn = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
    )

    path_output = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/03_processed/LHM_4.3.3/wofost_test/"
    )

    # load land use
    lgn = imod.idf.open(path_lgn)

    wofost_data = load_wofost_data(path_data, startjaar, eindjaar)
    annual_outputs = select_annual_outputs(wofost_data)

    # Align LGN raster with WOFOST output grid
    reference_grid = annual_outputs["act"]["stems_leaves"]["other_crops"].isel(time=0)

    xmin = reference_grid.x.min().item()
    xmax = reference_grid.x.max().item()
    ymin = reference_grid.y.min().item()
    ymax = reference_grid.y.max().item()

    lgn_ext = lgn.sel(x=slice(xmin, xmax)).sel(y=slice(ymax, ymin))
    # lgn_ext = lgn.sel(
    #     x=reference_grid.x,
    #     y=reference_grid.y,
    # )


    np.testing.assert_array_equal(
        lgn_ext.x.values,
        reference_grid.x.values,
    )

    np.testing.assert_array_equal(
        lgn_ext.y.values,
        reference_grid.y.values,
    )

    annual_outputs = correct_grass_yield(
        annual_outputs, stubble_yield=GRASS_STUBBLE_KG_HA, damage_terms=DAMAGE_TERMS
    )
    annual_outputs = set_annual_maximum_yields(
        wofost_data, annual_outputs, startjaar, eindjaar
    )
    annual_outputs = add_direct_and_wet_damage(annual_outputs)

    damage_kg_ha = calculate_all_damage_kg_ha(
        annual_outputs, damage_terms=EXTENDED_DAMAGE_TERMS
    )

    # long-term sums
    summed_outputs = sum_outputs_over_time(
        annual_outputs=annual_outputs,
        damage_kg_ha=damage_kg_ha,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    combined_summed_outputs = combine_outputs_by_crop(
        outputs=summed_outputs,
        lgn=lgn_ext,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    combined_summed_outputs = convert_dry_matter_yields(
        combined_outputs=combined_summed_outputs,
        lgn=lgn_ext,
        dry_matter_fractions=dry_matter_fractions,
    )

    yearly_outputs = prepare_annual_outputs_by_year(
        annual_outputs=annual_outputs,
        damage_kg_ha=damage_kg_ha,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    combined_yearly_outputs = combine_outputs_by_crop(
        outputs=yearly_outputs,
        lgn=lgn_ext,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    # -----------------------------------------
    # Convert WOFOST dry matter to product mass
    # -----------------------------------------

    # Preserve original outputs for validation
    original_yearly_outputs = combined_yearly_outputs

    # Apply conversion
    converted_yearly_outputs = convert_dry_matter_yields(
        combined_outputs=combined_yearly_outputs,
        lgn=lgn_ext,
        dry_matter_fractions=dry_matter_fractions,
    )

    # -----------------------------------------
    # Validate dry-matter conversion
    # -----------------------------------------

    original = original_yearly_outputs["reference_yield"]["total"]
    converted = converted_yearly_outputs["reference_yield"]["total"]

    print("\n--- DRY MATTER CONVERSION VALIDATION ---")

    for lgn_class in [1, 2, 3, 4, 5]:

        mask = lgn_ext == lgn_class

        original_values = original.where(mask)
        converted_values = converted.where(mask)

        # Mean values across all years and cells
        original_mean = original_values.mean().compute().item()
        converted_mean = converted_values.mean().compute().item()

        if lgn_class in dry_matter_fractions:
            expected_factor = 1.0 / dry_matter_fractions[lgn_class]
        else:
            expected_factor = 1.0

        actual_factor = (
            converted_mean / original_mean
            if original_mean != 0
            else float("nan")
        )

        print(
            f"LGN {lgn_class}: "
            f"original={original_mean:.2f}, "
            f"converted={converted_mean:.2f}, "
            f"expected factor={expected_factor:.3f}, "
            f"actual factor={actual_factor:.3f}"
        )

    # -----------------------------------------
    # Exact conversion checks
    # -----------------------------------------

    for lgn_class in [1, 2, 3, 4, 5]:

        mask = lgn_ext == lgn_class

        if lgn_class in dry_matter_fractions:
            expected = original / dry_matter_fractions[lgn_class]
        else:
            expected = original

        np.testing.assert_allclose(
            converted.where(mask).values,
            expected.where(mask).values,
            rtol=1e-6,
            atol=1e-6,
            equal_nan=True,
            err_msg=f"Conversion failed for LGN {lgn_class}",
        )

    print("\nAll dry-matter conversion checks passed!")

    combined_yearly_outputs = converted_yearly_outputs

    damage_fractions = calculate_damage_fractions(
        combined_outputs=combined_summed_outputs,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    damage_fractions_yearly = calculate_damage_fractions(
        combined_outputs=combined_yearly_outputs,
        damage_terms=EXTENDED_DAMAGE_TERMS,
    )

    number_of_years = eindjaar - startjaar + 1

    ## Referentieopbrengst (kg/ha)
    imod.idf.write(
        path_output / "referentieopbrengst" / f"referentieopbrengst_{startjaar}_{eindjaar}_kgha.idf",
        (combined_summed_outputs["reference_yield"]["total"] / number_of_years),
    )

    write_annual_idfs(
        data=combined_yearly_outputs["reference_yield"]["total"],
        output_folder=path_output / "referentieopbrengst",
        name="referentieopbrengst",
        start_year=startjaar,
        end_year=eindjaar,
        unit="kgha",
    )

    ## Actuele opbrengst (kg/ha)
    imod.idf.write(
        path_output / "actuele_opbrengst" / f"actuele_opbrengst_{startjaar}_{eindjaar}_kgha.idf",
        (combined_summed_outputs["actual_yield"]["total"] / number_of_years),
    )

    write_annual_idfs(
        data=combined_yearly_outputs["actual_yield"]["total"],
        output_folder=path_output / "actuele_opbrengst",
        name="actuele_opbrengst",
        start_year=startjaar,
        end_year=eindjaar,
        unit="kgha",
    )

    ## Schades (kg/ha)
    for damage_term in EXTENDED_DAMAGE_TERMS:
        imod.idf.write(
            path_output / damage_term / (f"{damage_term}_" f"{startjaar}_{eindjaar}_kgha.idf"),
            (
                combined_summed_outputs["damage_kg_ha"][damage_term]["total"]
                / number_of_years
            ),
        )

        write_annual_idfs(
            data=combined_yearly_outputs["damage_kg_ha"][damage_term]["total"],
            output_folder=path_output / damage_term,
            name=damage_term,
            start_year=startjaar,
            end_year=eindjaar,
            unit="kgha",
        )

    ## Schadepercentages
    for damage_term in EXTENDED_DAMAGE_TERMS:
        imod.idf.write(
            path_output / damage_term / (f"{damage_term}_" f"{startjaar}_{eindjaar}_perc.idf"),
            damage_fractions[damage_term],
        )

        write_annual_idfs(
            data=damage_fractions_yearly[damage_term],
            output_folder=path_output / damage_term,
            name=damage_term,
            start_year=startjaar,
            end_year=eindjaar,
            unit="perc",
        )


if __name__ == "__main__":
    main()
