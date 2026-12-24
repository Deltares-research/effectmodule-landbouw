from pathlib import Path

import geopandas as gpd
import imod
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

filepath_idf = Path(
    # "p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/01_raw/LHM_4.3.3/spatial/lgn/LGN250.IDF",
    "p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/04_model_input/LHM_4.3.3/spatial/lgn/LGN250.IDF"
)
filepath_asc = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/04_model_input/LHM_4.3.3/spatial/lgn/LGN250.asc"
)

# idf_data = imod.idf.open(filepath_idf)
asc_data = imod.rasterio.open(filepath_asc).squeeze()

######################################################
# sea mask
######################################################

path_to_sea_raster = r"n:/Projects/11210000/11210356/F. Other information/004 Informatie WBS_Hoogvliet/Grondwateroverlast/Analyse oude deltascenarios/data/2-interim/zee_raster.nc"
sea_raster = xr.open_dataarray(path_to_sea_raster)
sea_raster = sea_raster.interp_like(asc_data)

asc_data = asc_data.where(sea_raster.isnull())


#######################################################
# the plot
#######################################################

path_to_provinces_shapefile = "p:/11207812-somers-ontwikkeling/1-data/1-external/Bestuurlijke_grenzen/provincial_boundaries_2025.shp"
provinces = gpd.read_file(path_to_provinces_shapefile)

xmin, ymin, xmax, ymax = (139900, 436600, 141900, 438700)

data_subset = asc_data.sel(
    x=slice(xmin, xmax),
    y=slice(ymax, ymin),
)

from matplotlib.colors import BoundaryNorm, ListedColormap

levels = np.linspace(0, 22, 23)

# Generate colors for all intervals, including under/over
colors = plt.cm.viridis_r(np.linspace(0, 1, len(levels) + 1))

# Middle colors represent the six regular intervals
cmap = ListedColormap(colors[1:-1])

# First and last colors represent values outside the boundaries
cmap.set_under(colors[0])
cmap.set_over(colors[-1])
# cmap.set_bad("lightgrey")

norm = BoundaryNorm(
    boundaries=levels,
    ncolors=cmap.N,
    clip=False,
)

# fig, ax = plt.subplots()

# provinces.boundary.plot(
#     ax=ax,
#     lw=0.5,
#     color="black",
# )

# plt.show()

fig, ax = plt.subplots(figsize=(8.27, 11.69))

# ax.tick_params(
#     axis="both",
#     which="both",
#     labelbottom=False,
#     labelleft=False,
#     bottom=False,
#     left=False,
# )

ax.set_xlim([xmin, xmax])
ax.set_ylim([ymin, ymax])

im = data_subset.plot(
    ax=ax,
    cmap=cmap,
    norm=norm,
    add_labels=False,
    add_colorbar=False,
)


# provinces_simple = provinces.copy()

# provinces_simple["geometry"] = provinces.geometry.simplify(
#     tolerance=50,
#     preserve_topology=True,
# )

# provinces_simple.boundary.plot(
#     ax=ax,
#     lw=0.5,
#     color="black",
# )

print("Starting province boundaries", flush=True)

print("Number of provinces:", len(provinces), flush=True)
print("CRS:", provinces.crs, flush=True)
print("Geometry types:", provinces.geom_type.value_counts(), flush=True)

provinces.boundary.plot(ax=ax, lw=0.5, color="black")

print("Province boundaries completed", flush=True)

ax.set_title("LGN ASC")

cbar_ax = fig.add_axes([0.95, 0.2, 0.04, 0.6])  # Left, bottom, width, height.
cbar = fig.colorbar(
    im,
    cax=cbar_ax,
    boundaries=levels,
    ticks=levels,
    extend="both",
    orientation="vertical",
)

# plt.show()
plt.savefig(
    r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/Archive/lgn_grid_verschuiving/lgn_asc.png",
    bbox_inches="tight",
    dpi=300,
)

print("Done")
