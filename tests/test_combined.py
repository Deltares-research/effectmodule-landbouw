import numpy as np
import xarray as xr

from src.input_processing.combined import (
    calculate_drought_only_wofost_yield,
    combine_drought_only_yields,
    combine_total_yields,
    combine_wofost_fao_yields,
)


def test_combine_wofost_fao_yields():
    lgn = xr.DataArray(
        [1.0, 2.0, 5.0, 6.0, 7.0, 21.0, 22.0],
        dims="x",
    )

    wofost_yield = xr.DataArray(
        [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0],
        dims="x",
    )

    fao_yield = xr.DataArray(
        [100.0, 200.0, 300.0, 400.0, 500.0, 600.0, 700.0],
        dims="x",
    )

    result = combine_wofost_fao_yields(
        wofost_yield=wofost_yield,
        fao_yield=fao_yield,
        lgn=lgn,
    )

    expected = np.array(
        [
            10.0,  # LGN 1: WOFOST
            20.0,  # LGN 2: WOFOST
            30.0,  # LGN 5: WOFOST
            400.0,  # LGN 6: FAO
            500.0,  # LGN 7: FAO
            600.0,  # LGN 21: FAO
            np.nan,  # LGN 22: neither
        ]
    )

    np.testing.assert_array_equal(
        result.values,
        expected,
    )


def test_calculate_drought_only_wofost_yield():
    reference_yield = xr.DataArray([10000.0, 8000.0, 6000.0])

    drought_damage = xr.DataArray([2000.0, 500.0, 0.0])

    result = calculate_drought_only_wofost_yield(
        wofost_reference_yield=reference_yield,
        wofost_drought_damage=drought_damage,
    )

    expected = np.array([8000.0, 7500.0, 6000.0])

    np.testing.assert_array_equal(
        result.values,
        expected,
    )


def test_combine_total_yields():
    lgn = xr.DataArray(
        [1.0, 5.0, 6.0, 21.0, 22.0],
        dims="x",
    )

    wofost_reference_yield = xr.DataArray(
        [100.0, 200.0, 300.0, 400.0, 500.0],
        dims="x",
    )

    wofost_actual_yield = xr.DataArray(
        [80.0, 160.0, 240.0, 320.0, 400.0],
        dims="x",
    )

    fao_potential_yield = xr.DataArray(
        [1000.0, 2000.0, 3000.0, 4000.0, 5000.0],
        dims="x",
    )

    fao_actual_yield = xr.DataArray(
        [900.0, 1800.0, 2700.0, 3600.0, 4500.0],
        dims="x",
    )

    result = combine_total_yields(
        wofost_reference_yield=wofost_reference_yield,
        wofost_actual_yield=wofost_actual_yield,
        fao_potential_yield=fao_potential_yield,
        fao_actual_yield=fao_actual_yield,
        lgn=lgn,
    )

    np.testing.assert_array_equal(
        result["potential_yield"].values,
        [
            100.0,  # LGN 1: WOFOST
            200.0,  # LGN 5: WOFOST
            3000.0,  # LGN 6: FAO
            4000.0,  # LGN 21: FAO
            np.nan,  # LGN 22: neither
        ],
    )

    np.testing.assert_array_equal(
        result["actual_yield"].values,
        [
            80.0,
            160.0,
            2700.0,
            3600.0,
            np.nan,
        ],
    )


def test_combine_drought_only_yields():
    lgn = xr.DataArray(
        [1.0, 5.0, 6.0, 21.0, 22.0],
        dims="x",
    )

    wofost_reference_yield = xr.DataArray(
        [100.0, 200.0, 300.0, 400.0, 500.0],
        dims="x",
    )

    wofost_drought_damage = xr.DataArray(
        [10.0, 40.0, 60.0, 80.0, 100.0],
        dims="x",
    )

    fao_potential_yield = xr.DataArray(
        [1000.0, 2000.0, 3000.0, 4000.0, 5000.0],
        dims="x",
    )

    fao_actual_yield = xr.DataArray(
        [900.0, 1800.0, 2700.0, 3600.0, 4500.0],
        dims="x",
    )

    result = combine_drought_only_yields(
        wofost_reference_yield=wofost_reference_yield,
        wofost_drought_damage=wofost_drought_damage,
        fao_potential_yield=fao_potential_yield,
        fao_actual_yield=fao_actual_yield,
        lgn=lgn,
    )

    np.testing.assert_array_equal(
        result["potential_yield"].values,
        [
            100.0,
            200.0,
            3000.0,
            4000.0,
            np.nan,
        ],
    )

    np.testing.assert_array_equal(
        result["actual_yield"].values,
        [
            90.0,  # WOFOST: 100 - 10
            160.0,  # WOFOST: 200 - 40
            2700.0,  # FAO actual, NOT 300 - 60
            3600.0,  # FAO actual, NOT 400 - 80
            np.nan,
        ],
    )


def test_combine_wofost_fao_yields_preserves_time_dimension():
    lgn = xr.DataArray(
        [1.0, 6.0],
        dims="x",
    )

    wofost = xr.DataArray(
        [
            [10.0, 20.0],
            [30.0, 40.0],
        ],
        dims=("time", "x"),
        coords={"time": [2014, 2015]},
    )

    fao = xr.DataArray(
        [
            [100.0, 200.0],
            [300.0, 400.0],
        ],
        dims=("time", "x"),
        coords={"time": [2014, 2015]},
    )

    result = combine_wofost_fao_yields(
        wofost_yield=wofost,
        fao_yield=fao,
        lgn=lgn,
    )

    expected = np.array(
        [
            [10.0, 200.0],
            [30.0, 400.0],
        ]
    )

    np.testing.assert_array_equal(
        result.values,
        expected,
    )

    assert result.dims == ("time", "x")
