import geopandas as gpd
import imod
import numpy as np
import pandas as pd
import xarray as xr


def create_region_grid(
    region_shapefile: str,
    like: xr.DataArray,
    column: str | None = "Nummer",
) -> xr.DataArray:
    """
    Rasterize region polygons to the grid of a reference raster.

    Parameters
    ----------
    region_shapefile : str
        Path to the region shapefile.
    like : xr.DataArray
        Raster whose grid, extent and resolution will be used.
    column : str | None, default "Nummer"
        Attribute column to rasterize.

    Returns
    -------
    xr.DataArray
        Rasterized region grid.
    """

    if like.dims != ("y", "x"):
        raise ValueError(
            "Reference raster must have exactly dimensions "
            f"('y', 'x'), but received {like.dims} "
            f"with shape {like.shape}."
        )
    
    regions = gpd.read_file(region_shapefile)

    if column is None:
        column = "mask"
        regions[column] = 1.0
    else:
        if column not in regions.columns:
            raise ValueError(
                f"Column '{column}' not found in "
                f"{region_shapefile}. "
                f"Available columns: {list(regions.columns)}"
            )

        regions[column] = regions[column].astype(float)
        
    region_grid = imod.prepare.rasterize(
        geodataframe=regions,
        like=like,
        column=column,
        fill=np.nan,
    )

    return region_grid


def create_region_mapping(
    subregion_path,
    main_region_path,
) -> pd.Series:
    """
    Map subregions to main regions using a spatial join.

    Parameters
    ----------
    subregion_path
        Path to the subregion geometry file.
    main_region_path
        Path to the main-region geometry file.

    Returns
    -------
    pd.Series
        Main-region name indexed by subregion name.
    """
    subregions = gpd.read_file(subregion_path)
    subregions["geometry"] = subregions.representative_point()

    main_regions = gpd.read_file(main_region_path)

    joined_regions = gpd.sjoin(
        subregions,
        main_regions,
        how="left",
        predicate="within",
    )

    region_mapping = pd.Series(
        joined_regions["regionaam"].values,
        index=joined_regions["Naam"].values,
    )

    return region_mapping
