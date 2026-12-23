from pathlib import Path

import numpy as np
import xarray as xr


def convert_time_to_year(input_file: Path) -> None:
    """
    Convert a NetCDF time dimension to an integer year dimension.

    Assumes one observation per year.
    """

    # Read NetCDF
    ds = xr.open_dataset(input_file)

    print(f"\nProcessing: {input_file.name}")
    print("Original dimensions:", ds.sizes)

    # Check time dimension
    if "time" not in ds.dims:
        raise ValueError(
            f"No time dimension found in {input_file.name}"
        )

    # Extract years
    years = ds.time.dt.year.values.astype(int)

    # Verify one observation per year
    if len(np.unique(years)) != len(years):
        raise ValueError(
            f"Multiple observations per year in {input_file.name}"
        )

    # Replace time dimension with year
    ds = (
        ds.assign_coords(year=("time", years))
        .swap_dims({"time": "year"})
        .drop_vars("time")
    )

    print("New dimensions:", ds.sizes)
    print("Years:", ds.year.values)

    # Save to a new file
    output_file = input_file.with_stem(
        input_file.stem + "_annual"
    )

    ds.to_netcdf(output_file)

    print(f"Saved: {output_file}")


def main() -> None:

    folder = Path(
        r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/04_model_input/static_inputs/scenarios/REF2017BP18/"
    )

    files = [
        folder / "arbeidskosten_extended.nc",
        folder / "energiekosten_extended.nc",
    ]

    for file in files:
        convert_time_to_year(file)


if __name__ == "__main__":
    main()