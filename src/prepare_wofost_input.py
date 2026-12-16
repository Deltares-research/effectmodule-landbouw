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
        "Landbouw/Data/03_processed/LHM_4.3.3/wofost/"
    )

    # load land use
    lgn = imod.idf.open(path_lgn)

    wofost_data = load_wofost_data(path_data, startjaar, eindjaar)
    annual_outputs = select_annual_outputs(wofost_data)

    # Align LGN raster with WOFOST output grid
    reference_grid = annual_outputs["act"]["stems_leaves"]["other_crops"].isel(time=0)
    
    # for variable, components in annual_outputs.items():
    #     for component, crop_groups in components.items():
    #         for crop_group, data in crop_groups.items():

    #             valid_cells = data.notnull().sum(
    #                 dim=("y", "x")
    #             ).compute()

    #             print(f"\n{variable} - {component} - {crop_group}")

    #             if "time" in valid_cells.dims:
    #                 for time, count in zip(
    #                     valid_cells.time.values,
    #                     valid_cells.values,
    #                 ):
    #                     print(f"{time}: {int(count):,} valid cells")
    #             else:
    #                 print(
    #                     f"{int(valid_cells.item()):,} valid cells"
    #                 )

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
        annual_outputs, stubble_yield=GRASS_STUBBLE_KG_HA, damage_terms=DAMAGE_TERMS, lgn=lgn_ext
    )
    annual_outputs = set_annual_maximum_yields(
        wofost_data, annual_outputs, startjaar, eindjaar
    )
    annual_outputs = add_direct_and_wet_damage(annual_outputs)

    # Grassland-only mask
    grass_mask = lgn_ext == 1

    # Corrected drought damage
    dry_damage = annual_outputs["yld_dam_dry"]["storg_organs"]["grass"]

    # Number of missing grassland drought-damage cells
    missing_grass = (
        dry_damage.isnull() & grass_mask
    ).sum(dim=("y", "x")).compute()

    print("\n--- MISSING GRASSLAND DROUGHT DAMAGE ---")
    print(missing_grass)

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

    # # Compare annual grassland coverage
    # potential = combined_yearly_outputs["reference_yield"]["total"]
    # actual = combined_yearly_outputs["actual_yield"]["total"]

    # grass_mask = lgn_ext == 1

    # potential_grass = potential.where(grass_mask)
    # actual_grass = actual.where(grass_mask)

    # valid_potential = potential_grass.notnull()
    # valid_actual = actual_grass.notnull()

    # counts = xr.Dataset(
    #     {
    #         "potential": valid_potential.sum(dim=("y", "x")),
    #         "actual": valid_actual.sum(dim=("y", "x")),
    #         "only_potential": (
    #             valid_potential & ~valid_actual
    #         ).sum(dim=("y", "x")),
    #     }
    # ).compute()

    # print("\n--- ANNUAL WOFOST GRASSLAND COVERAGE ---")
    # print(counts)

    # Apply conversion
    combined_yearly_outputs = convert_dry_matter_yields(
        combined_outputs=combined_yearly_outputs,
        lgn=lgn_ext,
        dry_matter_fractions=dry_matter_fractions,
    )

    # -----------------------------------------
    # Combined grassland drought-damage coverage
    # -----------------------------------------

    reference = combined_yearly_outputs["reference_yield"]["total"]

    damage = combined_yearly_outputs["damage_kg_ha"]["dam_dry"]["total"]

    grass_mask = lgn_ext == 1

    reference_valid = reference.notnull() & grass_mask
    damage_valid = damage.notnull() & grass_mask

    counts = xr.Dataset(
        {
            "reference": reference_valid.sum(dim=("y", "x")),
            "damage": damage_valid.sum(dim=("y", "x")),
            "reference_only": (
                reference_valid & ~damage_valid
            ).sum(dim=("y", "x")),
        }
    ).compute()

    print("\n--- COMBINED GRASSLAND DROUGHT-DAMAGE COVERAGE ---")
    print(counts)

    # # -----------------------------------------
    # # Check grassland drought-damage coverage
    # # -----------------------------------------

    # reference = combined_yearly_outputs["reference_yield"]["total"]

    # damage = combined_yearly_outputs["damage_kg_ha"]["dam_dry"]["total"]

    # grass_mask = lgn_ext == 1

    # reference_grass = reference.where(grass_mask)
    # damage_grass = damage.where(grass_mask)

    # # Count valid cells
    # valid_reference = reference_grass.notnull()
    # valid_damage = damage_grass.notnull()

    # counts = xr.Dataset(
    #     {
    #         "reference": valid_reference.sum(dim=("y", "x")),
    #         "damage": valid_damage.sum(dim=("y", "x")),
    #         "reference_only": (
    #             valid_reference & ~valid_damage
    #         ).sum(dim=("y", "x")),
    #     }
    # ).compute()

    # print("\n--- ANNUAL GRASSLAND DROUGHT-DAMAGE COVERAGE ---")
    # print(counts)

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

    # -----------------------------------------
    # Diagnose finite values before writing
    # -----------------------------------------

    # damage = combined_yearly_outputs[
    #     "damage_kg_ha"
    # ]["dam_dry"]["total"]

    # grass_mask = lgn_ext == 1

    # print("\n--- BEFORE WRITING DAM_DRY ---")

    # for year in range(startjaar, eindjaar + 1):

    #     damage_year = damage.sel(time=year).where(grass_mask)

    #     n_notnull = damage_year.notnull().sum().compute().item()

    #     n_finite = (
    #         np.isfinite(damage_year)
    #         .sum()
    #         .compute()
    #         .item()
    #     )

    #     n_inf = (
    #         np.isinf(damage_year)
    #         .sum()
    #         .compute()
    #         .item()
    #     )

    #     print(
    #         f"{year}: "
    #         f"notnull={n_notnull:,}, "
    #         f"finite={n_finite:,}, "
    #         f"infinite={n_inf:,}"
    #     )

    # # In-memory annual drought damage
    # damage = combined_yearly_outputs[
    #     "damage_kg_ha"
    # ]["dam_dry"]["total"]

    # grass_mask = lgn_ext == 1

    # print("\n--- BEFORE WRITING DAM_DRY ---")

    # for year in range(startjaar, eindjaar + 1):

    #     damage_year = damage.sel(time=year)

    #     n_valid = damage_year.where(
    #         grass_mask
    #     ).notnull().sum().compute().item()

    #     print(f"{year}: {n_valid:,} valid grassland cells")

    # damage = combined_yearly_outputs[
    #     "damage_kg_ha"
    # ]["dam_dry"]["total"]

    # grass_mask = lgn_ext == 1

    # damage_2014 = damage.sel(time=2014).where(grass_mask)

    # print("\n--- DAM_DRY 2014 VALUE DIAGNOSTICS ---")

    # print(
    #     "Minimum:",
    #     damage_2014.min().compute().item(),
    # )

    # print(
    #     "Maximum:",
    #     damage_2014.max().compute().item(),
    # )

    # for value in [-9999, -999, 1e20, 1e30]:
    #     count = (
    #         (damage_2014 == value)
    #         .sum()
    #         .compute()
    #         .item()
    #     )

    #     print(f"Cells equal to {value}: {count:,}")

    # # In-memory raster
    # before = (
    #     combined_yearly_outputs["damage_kg_ha"]["dam_dry"]["total"]
    #     .sel(time=2014)
    # )

    # # Written IDF
    # path = (
    #     path_output
    #     / "dam_dry"
    #     / "dam_dry_2014_kgha.idf"
    # )

    # after = imod.idf.open(path).squeeze()

    # # Align the two rasters
    # before = before.sel(
    #     x=after.x,
    #     y=after.y,
    # )

    # # Compare grassland cells only
    # grass_mask = lgn_ext.sel(
    #     x=after.x,
    #     y=after.y,
    # ) == 1

    # lost_cells = (
    #     before.notnull()
    #     & after.isnull()
    #     & grass_mask
    # )

    # print(
    #     "Cells lost after writing:",
    #     lost_cells.sum().compute().item(),
    # )

    # print(
    #     "Values before writing at lost cells:"
    # )

    # print(
    #     before.where(lost_cells)
    #     .min()
    #     .compute()
    #     .item()
    # )

    # print(
    #     before.where(lost_cells)
    #     .max()
    #     .compute()
    #     .item()
    # )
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
