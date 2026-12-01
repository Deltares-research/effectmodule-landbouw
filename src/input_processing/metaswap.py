from pathlib import Path

import imod
import xarray as xr

M_TO_MM = 1000.0


def aggregate_decade_transpiration(
    files: list[Path],
) -> xr.DataArray:
    """
    Aggregate transpiration from m/decade to m/year.
    """
    data = xr.concat(
        [imod.idf.open(path) for path in files],
        dim="time",
    )

    annual_data = data.groupby("time.year").sum(
        dim="time",
        skipna=True,
        min_count=1,
    )

    annual_data = annual_data * M_TO_MM

    return annual_data
