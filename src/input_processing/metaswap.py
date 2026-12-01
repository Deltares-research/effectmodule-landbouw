from pathlib import Path

import imod
import xarray as xr


def aggregate_decade_transpiration(
    files: list[Path],
) -> xr.DataArray:
    """
    Aggregate transpiration from mm/decade to mm/year.

    Parameters
    ----------
    files : list[Path]
        List of file paths to the input IDF files.

    Returns
    -------
    xr.DataArray
        Annual aggregated transpiration data.
    """
    data = xr.concat(
        [imod.idf.open(path) for path in files],
        dim="time",
    )

    if "layer" in data.dims:
        data = data.sel(layer=1).drop("layer")
        
    annual_data = data.groupby("time.year").sum(
        dim="time",
        skipna=True,
        min_count=1,
    )

    return annual_data
