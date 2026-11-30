"""Combine WOFOST and FAO crop-yield inputs."""

import numpy as np
import xarray as xr

WOFOST_LGN_CLASSES = [1, 2, 3, 4, 5]
FAO_LGN_CLASSES = [6, 7, 9, 10, 21]


def combine_wofost_fao_yields(
    wofost_yield: xr.DataArray,
    fao_yield: xr.DataArray,
    lgn: xr.DataArray,
) -> xr.DataArray:
    """
    Combine WOFOST and FAO crop yields based on LGN crop classes.

    WOFOST supplies crop yields for LGN classes 1 through 5.
    FAO supplies crop yields for LGN classes 6, 7, 9, 10, and 21.
    All other LGN classes are set to NaN.

    Parameters
    ----------
    wofost_yield : xr.DataArray
        WOFOST crop yield in kg/ha.
    fao_yield : xr.DataArray
        FAO crop yield in kg/ha.
    lgn : xr.DataArray
        LGN land-use raster.

    Returns
    -------
    xr.DataArray
        Combined WOFOST and FAO crop yield in kg/ha.
    """
    combined_yield = xr.where(
        lgn.isin(WOFOST_LGN_CLASSES),
        wofost_yield,
        xr.where(
            lgn.isin(FAO_LGN_CLASSES),
            fao_yield,
            np.nan,
        ),
    )

    combined_yield = combined_yield.transpose(*wofost_yield.dims)

    return combined_yield


def calculate_drought_only_wofost_yield(
    wofost_reference_yield: xr.DataArray,
    wofost_drought_damage: xr.DataArray,
) -> xr.DataArray:
    """
    Calculate WOFOST actual yield considering drought damage only.

    Parameters
    ----------
    wofost_reference_yield : xr.DataArray
        WOFOST reference yield in kg/ha.
    wofost_drought_damage : xr.DataArray
        WOFOST drought damage in kg/ha.

    Returns
    -------
    xr.DataArray
        WOFOST yield after drought damage in kg/ha.
    """
    return wofost_reference_yield - wofost_drought_damage


def combine_total_yields(
    wofost_reference_yield: xr.DataArray,
    wofost_actual_yield: xr.DataArray,
    fao_potential_yield: xr.DataArray,
    fao_actual_yield: xr.DataArray,
    lgn: xr.DataArray,
) -> xr.Dataset:
    """
    Combine annual WOFOST and FAO potential and actual yields.

    Parameters
    ----------
    wofost_reference_yield : xr.DataArray
        WOFOST reference yield in kg/ha.
    wofost_actual_yield : xr.DataArray
        WOFOST actual yield in kg/ha.
    fao_potential_yield : xr.DataArray
        FAO potential yield in kg/ha.
    fao_actual_yield : xr.DataArray
        FAO actual yield in kg/ha.
    lgn : xr.DataArray
        LGN land-use raster.

    Returns
    -------
    xr.Dataset
        Combined potential and actual yield in kg/ha.
    """
    potential_yield = combine_wofost_fao_yields(
        wofost_yield=wofost_reference_yield,
        fao_yield=fao_potential_yield,
        lgn=lgn,
    )

    actual_yield = combine_wofost_fao_yields(
        wofost_yield=wofost_actual_yield,
        fao_yield=fao_actual_yield,
        lgn=lgn,
    )

    return xr.Dataset(
        {
            "potential_yield": potential_yield,
            "actual_yield": actual_yield,
        }
    )


def combine_drought_only_yields(
    wofost_reference_yield: xr.DataArray,
    wofost_drought_damage: xr.DataArray,
    fao_potential_yield: xr.DataArray,
    fao_actual_yield: xr.DataArray,
    lgn: xr.DataArray,
) -> xr.Dataset:
    """
    Combine WOFOST drought-only and FAO crop yields.

    For WOFOST crops, actual yield is calculated as reference yield
    minus drought damage. For FAO crops, the supplied FAO actual
    yield is used.

    Parameters
    ----------
    wofost_reference_yield : xr.DataArray
        WOFOST reference yield in kg/ha.
    wofost_drought_damage : xr.DataArray
        WOFOST drought damage in kg/ha.
    fao_potential_yield : xr.DataArray
        FAO potential yield in kg/ha.
    fao_actual_yield : xr.DataArray
        FAO actual yield in kg/ha.
    lgn : xr.DataArray
        LGN land-use raster.

    Returns
    -------
    xr.Dataset
        Combined potential and drought-only actual yield in kg/ha.
    """
    wofost_drought_only_yield = calculate_drought_only_wofost_yield(
        wofost_reference_yield=wofost_reference_yield,
        wofost_drought_damage=wofost_drought_damage,
    )

    potential_yield = combine_wofost_fao_yields(
        wofost_yield=wofost_reference_yield,
        fao_yield=fao_potential_yield,
        lgn=lgn,
    )

    actual_yield = combine_wofost_fao_yields(
        wofost_yield=wofost_drought_only_yield,
        fao_yield=fao_actual_yield,
        lgn=lgn,
    )

    return xr.Dataset(
        {
            "potential_yield": potential_yield,
            "actual_yield": actual_yield,
        }
    )
