import numpy as np
import pandas as pd
import xarray as xr


def aggregate_by_crop_and_region(
    data: xr.DataArray,
    landgebruik: xr.DataArray,
    regio: xr.DataArray,
    areagrid: xr.DataArray,
    perha: bool,
) -> pd.DataFrame:
    """
    Returns a summarized DataFrame of the input data aggregated by land use and region.

    Parameters
    ----------
    data : xr.DataArray
        The input data array to be aggregated.
    landgebruik : xr.DataArray
        The land use array corresponding to the input data.
    regio : xr.DataArray
        The region array corresponding to the input data.
    areagrid : xr.DataArray
        The area in m2 per grid cell.
    perha : bool
        Boolean indication wether "data" is expressed per hectare.
        If True, the data will be multiplied by the area in hectares per grid cell.

    Returns
    -------
    sum_df : pd.DataFrame
        The summarized DataFrame with data aggregated by land use and region.
    """

    mask_area = regio.notnull()
    data = data * mask_area
    regio = regio * mask_area

    # Convert areagrid from m2 to ha
    areagrid = areagrid * 0.0001
    if perha:
        data = data * areagrid

    regio.name = "regio"
    data.name = "data"

    # Align spatial inputs to the yield data grid
    reference_grid = data

    landgebruik = landgebruik.sel(
        x=reference_grid.x,
        y=reference_grid.y,
    )

    regio = regio.sel(
        x=reference_grid.x,
        y=reference_grid.y,
    )

    areagrid = areagrid.sel(
        x=reference_grid.x,
        y=reference_grid.y,
    )

    for name, raster in {
        "landgebruik": landgebruik,
        "regio": regio,
        "areagrid": areagrid,
    }.items():

        np.testing.assert_array_equal(
            raster.x.values,
            data.x.values,
            err_msg=f"X coordinates differ for {name}",
        )

        np.testing.assert_array_equal(
            raster.y.values,
            data.y.values,
            err_msg=f"Y coordinates differ for {name}",
        )

    database = xr.merge([data, landgebruik, regio, areagrid], compat="override") 
    database = database.where(database.landgebruik != -9999)
    # database['year'] = database.data.time.dt.year

    database = database.compute()
    crop_regio_sum_da = database.groupby(["landgebruik", "regio"]).sum()

    # calculate yearlyd data from smaller timesteps
    if "time" in crop_regio_sum_da.dims:
        crop_regio_sum_da["yearly_data"] = (
            crop_regio_sum_da["data"].groupby(crop_regio_sum_da.time.dt.year).sum()
        )
        sum_df = (
            crop_regio_sum_da[["yearly_data", "areaal"]]
            .to_dataframe()
            .drop(["dx", "dy"], axis=1)
        )
        sum_df["data"] = sum_df["yearly_data"] / sum_df["areaal"]
        sum_df = sum_df.drop("yearly_data", axis=1)
    else:
        sum_df = (
            crop_regio_sum_da[["data", "areaal"]]
            .to_dataframe()
            .drop(["dx", "dy"], axis=1)
        )
        sum_df["data"] = sum_df["data"] / sum_df["areaal"]
    if "spatial_ref" in sum_df.columns:
        sum_df = sum_df.drop("spatial_ref", axis=1)
    return sum_df


def create_cropdata(
    potASC_combi,
    act_dry_ASC_combi,
    Ylderv_med_combi,
    arbdASC_sce,
    enrgASC_sce,
    landgebruik_sce,
    landgebruik_ref,
    regios_ar,
    areaalasc_sce,
    areaalasc_ref,
    years,
):
    """
    Create the crop database used as input for the Prijstool.

    Parameters
    ----------
    potASC_combi : xr.DataArray
        Potential yield.
    act_dry_ASC_combi : xr.DataArray
        Actual yield.
    Ylderv_med_combi : xr.DataArray
        Reference median yield loss.
    arbdASC_sce : xr.DataArray
        Labour costs.
    enrgASC_sce : xr.DataArray
        Energy costs.
    landgebruik_sce : xr.DataArray
        Scenario land use.
    landgebruik_ref : xr.DataArray
        Reference land use.
    regios_ar : xr.DataArray
        Rasterized regions.
    areaalasc_sce : xr.DataArray
        Scenario cell area.
    areaalasc_ref : xr.DataArray
        Reference cell area.
    years : np.ndarray
        Years to include.

    Returns
    -------
    pd.DataFrame
        Crop database.
    """

    # Load Yield
    # MvdV 191128 added switch perha to muliply with ha per cell or not Tru for yields, Slase for costs
    pot_opbrengst = aggregate_by_crop_and_region(
        potASC_combi[potASC_combi.year.isin(years)],
        landgebruik_sce,
        regios_ar,
        areaalasc_sce,
        perha=True,
    ).rename(
        columns={
            "data": "pot_opbrengst",
            "Areagrid": "areaal",
        }
    )

    act_opbrengst = (
        aggregate_by_crop_and_region(
            act_dry_ASC_combi[act_dry_ASC_combi.year.isin(years)],
            landgebruik_sce,
            regios_ar,
            areaalasc_sce,
            perha=True,
        )
        .drop(columns=["areaal"])
        .rename(columns={"data": "act_opbrengst"})
    )

    ref_med_derving = (
        aggregate_by_crop_and_region(
            Ylderv_med_combi,
            landgebruik_ref,
            regios_ar,
            areaalasc_ref,
            perha=True,
        )
        .drop(columns=["areaal"])
        .rename(columns={"data": "ref_med_derv"})
    )

    # Load Labor costs
    # MvdV 191128 added switch perha to muliply with ha per cell or not Tru for yields, Slase for costs
    arbeidskosten = (
        aggregate_by_crop_and_region(
            arbdASC_sce[arbdASC_sce.time.dt.year.isin(years)],
            landgebruik_sce,
            regios_ar,
            areaalasc_sce,
            perha=False,
        )
        .drop(columns=["areaal"])
        .rename(columns={"data": "arbeidskosten"})
    )

    # Load Energy costs
    energiekosten = (
        aggregate_by_crop_and_region(
            enrgASC_sce[enrgASC_sce.time.dt.year.isin(years)],
            landgebruik_sce,
            regios_ar,
            areaalasc_sce,
            perha=False,
        )
        .drop(columns=["areaal"])
        .rename(columns={"data": "energiekosten"})
    )

    # Merge Potential and Actual Yield and make Crop Database
    cropdata = act_opbrengst.merge(
        pot_opbrengst,
        left_index=True,
        right_index=True,
    )

    cropdata = cropdata.merge(
        ref_med_derving,
        left_index=True,
        right_index=True,
    )

    cropdata = cropdata.merge(
        arbeidskosten,
        left_index=True,
        right_index=True,
    )

    cropdata = cropdata.merge(
        energiekosten,
        left_index=True,
        right_index=True,
    )

    return cropdata


def create_cropdata_xr(
    cropdata: pd.DataFrame,
    crop_prices: pd.DataFrame,
    elasticity: pd.DataFrame,
) -> xr.Dataset:
    """
    Convert crop data to an xarray Dataset and add missing regions.

    Crop numbers are mapped to crop names using the elasticity data.
    Regions present in the crop-price data but absent from the crop
    data are added and filled with zeros.

    Parameters
    ----------
    cropdata : pd.DataFrame
        Crop data containing the columns 'Crop', 'Area', and 'Year'.
    crop_prices : pd.DataFrame
        Crop-price data containing the 'regio_nummer' column.
    elasticity : pd.DataFrame
        Elasticity data containing the mapping between crop numbers
        and crop names.

    Returns
    -------
    xr.Dataset
        Crop data indexed by Crop, Area, and Year, including missing
        regions filled with zeros.
    """
    cropdata = cropdata.copy()

    print(
        "Before mapping:",
        cropdata.duplicated(
            subset=["Crop", "Area", "Year"],
            keep=False,
        ).sum(),
        "duplicate rows",
    )

    crop_name_num = pd.Series(
        elasticity.columns,
        index=elasticity.loc["nummer"],
    )

    # Preserve original crop numbers
    cropdata["Cropnum"] = cropdata["Crop"]

    unmapped = cropdata[
        ~cropdata["Cropnum"].isin(crop_name_num.index)
    ]

    print("\n--- UNMAPPED CROPS ---")

    print("Rows excluded:", len(unmapped))

    print("Crop numbers excluded:")
    print(sorted(unmapped["Cropnum"].unique()))

    print("Agricultural area excluded (ha):")
    print(
        unmapped.groupby("Cropnum")["areaal"]
        .sum()
    )

    # Keep only crops supported by the Prijstool
    cropdata = cropdata[
        cropdata["Cropnum"].isin(crop_name_num.index)
    ].copy()

    # Map crop numbers to economic crop names
    cropdata["Crop"] = cropdata["Cropnum"].map(crop_name_num)

    print(
        "After filtering and mapping:",
        cropdata.duplicated(
            subset=["Crop", "Area", "Year"],
            keep=False,
        ).sum(),
        "duplicate rows",
    )

    # Verify that all remaining crops were mapped
    assert cropdata["Crop"].notna().all()

    # Create unique crop-region-year index
    cropdata = cropdata.set_index(["Crop", "Area", "Year"])

    assert cropdata.index.is_unique

    not_present_regions = crop_prices.regio_nummer[
        ~crop_prices.regio_nummer.isin(cropdata.index.get_level_values("Area").unique())
    ]

    for region in not_present_regions:
        add_region = pd.MultiIndex.from_product(
            [
                cropdata.index.get_level_values("Crop").unique(),
                [region],
                cropdata.index.get_level_values("Year").unique(),
            ],
            names=cropdata.index.names,
        )

        add_region_df = pd.DataFrame(
            0.0,
            index=add_region,
            columns=cropdata.columns,
        )

        cropdata = pd.concat([cropdata, add_region_df]).sort_index()

    return cropdata.to_xarray().fillna(0)


def finalise_cropdata(cropdata: pd.DataFrame, scenario: str) -> pd.DataFrame:
    """
    Finalize the crop data by adding the scenario and resetting the index.

    Parameters
    ----------
    cropdata : pd.DataFrame
        Crop database.
    scenario : str
        Scenario name.

    Returns
    -------
    pd.DataFrame
        Finalised crop database.
    """
    cropdata = cropdata.copy()

    cropdata["Scenario"] = scenario

    cropdata.reset_index(inplace=True)

    cropdata = cropdata[
        [
            "regio",
            "landgebruik",
            "act_opbrengst",
            "pot_opbrengst",
            "areaal",
            # "damage_calculation_yield",
            "derv_opbrengst",
            "ref_med_derv",
            "arbeidskosten",
            "energiekosten",
            "year",
            "Scenario",
        ]
    ]

    cropdata = cropdata.rename(columns={"year": "Year"})

    return cropdata
