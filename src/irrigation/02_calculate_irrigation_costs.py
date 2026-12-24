"""
Prepare annual irrigation volumes and costs from MetaSWAP outputs.

Annual surface-water irrigation (bdgPssw) and groundwater
irrigation (bdgPsgw) are combined to calculate total annual
irrigation in millimetres.

Labour and energy costs are calculated using fixed cost
coefficients and the agricultural area per grid cell.
"""

from datetime import datetime
from pathlib import Path

import imod
import xarray as xr


def main() -> None:
    """Calculate annual irrigation volumes and associated costs."""

    start_time = datetime.now()

    # Configuration
    start_year = 2014
    end_year = 2025

    # Cost coefficients (EUR/mm/ha)
    F_arbeidskosten = 0.50
    F_energiekosten = 1.56

    data_root = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data")

    input_folder = data_root / "02_preprocessed/LHM_4.3.3/metaswap/irrigation"

    output_folder_irrigation = data_root / "03_processed/LHM_4.3.3/irrigation"
    output_folder_costs = data_root / "04_model_input/LHM_4.3.3/irrigation"

    area_file = data_root / "04_model_input/LHM_4.3.3/spatial/uopp/UOPP.asc"

    output_folder_irrigation.mkdir(
        parents=True,
        exist_ok=True,
    )
    output_folder_costs.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Load agricultural area (m2 per cell)
    F_areaal = imod.rasterio.open(area_file)

    # Convert area to hectares
    area_ha = F_areaal / 10000

    # -----------------------------------------
    # Align agricultural area to irrigation grid
    # -----------------------------------------

    # Use the first year's irrigation raster as reference
    reference_grid = imod.rasterio.open(
        input_folder / f"bdgPssw/bdgPssw_{start_year}.asc"
    )

    # Crop agricultural area to irrigation grid
    area_aligned = area_ha.sel(
        x=reference_grid.x,
        y=reference_grid.y,
    )

    # Verify exact alignment
    assert area_aligned.x.equals(reference_grid.x)
    assert area_aligned.y.equals(reference_grid.y)

    assert area_aligned.shape == reference_grid.shape

    # Collect annual results for the period NetCDF
    irrigation_period = []
    labour_costs_period = []
    energy_costs_period = []

    # Process annual irrigation rasters
    for year in range(start_year, end_year + 1):

        print(f"Processing irrigation for {year}")

        # Load annual irrigation components (mm)
        pssw = imod.rasterio.open(input_folder / f"bdgPssw/bdgPssw_{year}.asc")

        psgw = imod.rasterio.open(input_folder / f"bdgPsgw/bdgPsgw_{year}.asc")

        # -----------------------------------------
        # Align agricultural area to irrigation grid
        # -----------------------------------------

        area_aligned = area_ha.sel(
            x=pssw.x,
            y=pssw.y,
        )

        # Verify exact alignment
        assert area_aligned.x.equals(pssw.x)
        assert area_aligned.y.equals(pssw.y)

        assert area_aligned.shape == pssw.shape

        # Verify matching grids
        pssw, psgw, area_aligned = xr.align(
            pssw,
            psgw,
            area_aligned,
            join="exact",
        )

        print("\n--- ALIGNED GRID CHECK ---")

        print("Pssw shape:", pssw.shape)
        print("Psgw shape:", psgw.shape)
        print("Area shape:", area_aligned.shape)

        print("X coordinates equal:", area_aligned.x.equals(pssw.x))
        print("Y coordinates equal:", area_aligned.y.equals(pssw.y))

        # Calculate total annual irrigation (mm)
        irrigation_mm = pssw + psgw

        # Calculate annual costs (EUR per cell)
        labour_costs = irrigation_mm * F_arbeidskosten * area_aligned

        energy_costs = irrigation_mm * F_energiekosten * area_aligned

        # Store annual results
        irrigation_period.append(irrigation_mm)
        labour_costs_period.append(labour_costs)
        energy_costs_period.append(energy_costs)

        # Write outputs
        imod.rasterio.save(
            output_folder_irrigation / f"beregening_mm_{year}.asc",
            irrigation_mm,
            nodata=-9999,
        )

        imod.rasterio.save(
            output_folder_costs / f"arbeidskosten_{year}.asc",
            labour_costs,
            nodata=-9999,
        )

        imod.rasterio.save(
            output_folder_costs / f"energiekosten_{year}.asc",
            energy_costs,
            nodata=-9999,
        )

        # -----------------------------------------
        # Write annual NetCDF files
        # -----------------------------------------

        irrigation_mm.rename("irrigation_mm").to_netcdf(
            output_folder_irrigation / f"beregening_mm_{year}.nc"
        )

        labour_costs.rename("labour_costs").to_netcdf(
            output_folder_costs / f"arbeidskosten_{year}.nc"
        )

        energy_costs.rename("energy_costs").to_netcdf(
            output_folder_costs / f"energiekosten_{year}.nc"
        )

        print(f"Finished year {year}")

    # -----------------------------------------
    # Combine annual results into period data
    # -----------------------------------------

    years = xr.IndexVariable(
        "year",
        range(start_year, end_year + 1),
    )

    irrigation_all_years = xr.concat(
        irrigation_period,
        dim=years,
    )

    labour_costs_all_years = xr.concat(
        labour_costs_period,
        dim=years,
    )

    energy_costs_all_years = xr.concat(
        energy_costs_period,
        dim=years,
    )

    # -----------------------------------------
    # Write separate period NetCDF files
    # -----------------------------------------

    period = f"{start_year}_{end_year}"

    irrigation_all_years.rename("irrigation_mm").to_netcdf(
        output_folder_irrigation / f"beregening_mm_{period}.nc"
    )

    labour_costs_all_years.rename("labour_costs").to_netcdf(
        output_folder_costs / f"arbeidskosten_{period}.nc"
    )

    energy_costs_all_years.rename("energy_costs").to_netcdf(
        output_folder_costs / f"energiekosten_{period}.nc"
    )

    print(f"Period NetCDF files written for {period}")

    print(f"\nDuration: {datetime.now() - start_time}")


if __name__ == "__main__":
    main()
