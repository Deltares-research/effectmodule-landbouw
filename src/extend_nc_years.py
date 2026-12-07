from pathlib import Path

import pandas as pd
import xarray as xr


def extend_scenario_years(input_path: Path, output_path: Path) -> None:
    """Duplicate 1911-2011 data as 2012-2112."""

    with xr.open_dataset(input_path) as ds:
        # Extract original years
        original_years = ds.time.dt.year.values

        print(f"\nProcessing: {input_path.name}")
        print(f"Original years: {original_years.min()}-{original_years.max()}")

        # Select the period to duplicate
        source = ds.sel(
            time=ds.time.dt.year.isin(range(1911, 2012))
        )

        if source.sizes["time"] != 101:
            raise ValueError(
                f"Expected 101 time steps, found {source.sizes['time']}"
            )

        # Create new time coordinates, preserving month and day
        new_times = [
            pd.Timestamp(
                year=int(t.year) + 101,
                month=int(t.month),
                day=int(t.day),
            )
            for t in source.time.to_index()
        ]

        # Duplicate data with shifted coordinates
        duplicated = source.assign_coords(time=new_times)

        # Append to original dataset
        extended = xr.concat(
            [ds, duplicated],
            dim="time",
        )

        # Write new NetCDF
        extended.to_netcdf(output_path)

        print("Extended years: 1911-2112")
        print(f"Saved to: {output_path}")


def main() -> None:

    folder = Path(
        "P:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/04_model_input/static_inputs/"
        "scenarios/REF2017BP18"
    )

    for filename in ["arbeidskosten.nc", "energiekosten.nc"]:

        input_path = folder / filename

        output_path = folder / filename.replace(
            ".nc", "_extended.nc"
        )

        extend_scenario_years(input_path, output_path)


if __name__ == "__main__":
    main()