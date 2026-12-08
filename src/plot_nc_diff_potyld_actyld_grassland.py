from pathlib import Path

import geopandas as gpd
import imod
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

WOFOST_LGN_CLASSES = [1, 2, 3, 4, 5]
FAO_LGN_CLASSES = [6, 7, 9, 10, 21]

file = r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/Archive/Invoer/REF2017BP18/PotYld.nc"
file_actyld = r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/Archive/Invoer/REF2017BP18/ActYld.nc"
# file = r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/02_preprocessed/LHM_4.3.3/metaswap/fao/msw_Tpot/msw_Tpot_2014.asc"
# Read raster
# data = imod.rasterio.open(file).squeeze()
data = xr.open_dataarray(file)
data = data.sel(time="1911-12-31")
data_actyld = xr.open_dataarray(file_actyld)
data_actyld = data_actyld.sel(time="1911-12-31")

# data = data.where(abs(data) < 1e37)

# Remove singleton dimensions if present
# data = data.squeeze()

###############################################################
# mask lgn classes based on FAO_LGN_CLASSES
###############################################################

path_lgn = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
)

# Load land use
lgn = imod.idf.open(path_lgn)

# Align LGN to the Tpot grid
lgn_aligned = lgn.sel(
    x=data.x,
    y=data.y,
)

# Create mask for FAO crop classes
mask = lgn_aligned.isin([1])

# Apply mask
data = data.where(mask)
data_actyld = data_actyld.where(mask)

diff = data - data_actyld

######################################################
# sea mask
######################################################

path_to_sea_raster = r"n:/Projects/11210000/11210356/F. Other information/004 Informatie WBS_Hoogvliet/Grondwateroverlast/Analyse oude deltascenarios/data/2-interim/zee_raster.nc"
sea_raster = xr.open_dataarray(path_to_sea_raster)
sea_raster = sea_raster.interp_like(data)

diff = diff.where(sea_raster.isnull())

#######################################################
# some diagnostics
#######################################################

diff = diff.compute()

print("Minimum:", diff.min().item())
print("Maximum:", diff.max().item())
print("Mean:", diff.mean().item())
print("Median:", diff.median().item())
print("NaN cells:", diff.isnull().sum().item())

#######################################################
# the plot
#######################################################

path_to_provinces_shapefile = "p:/11207812-somers-ontwikkeling/1-data/1-external/Bestuurlijke_grenzen/provincial_boundaries_2025.shp"
provinces = gpd.read_file(path_to_provinces_shapefile)

xmin, ymin, xmax, ymax = (0.0, 300000.0, 281000.0, 625000.0)

# levels = [0, 0.5, 1, 2, 5, 10]
# levels = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]
# levels = [-800, -700, -600, -500, -400, -300, -200]

from matplotlib.colors import BoundaryNorm, ListedColormap

# levels = [0, 20_000, 40_000, 60_000, 80_000, 100_000]
levels = [0, 5_000, 10_000, 15_000, 20_000, 25_000, 30_000]  # , 40_000]

# Generate colors for all intervals, including under/over
colors = plt.cm.viridis(np.linspace(0, 1, len(levels)))

# Middle colors represent the six regular intervals
cmap = ListedColormap(colors[0:-1])

# First and last colors represent values outside the boundaries
# cmap.set_under(colors[0])
cmap.set_over(colors[-1])
# cmap.set_bad("lightgrey")

norm = BoundaryNorm(
    boundaries=levels,
    ncolors=cmap.N,
    clip=False,
)

# # colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(levels) + 1))
# colors = plt.cm.viridis_r(np.linspace(0, 1, len(levels) - 1))
# # c_rgba = matplotlib.colors.to_rgba("lightgrey")
# # colors = np.vstack((colors, c_rgba))

# cmap = matplotlib.colors.ListedColormap(colors)

# # Missing values
# cmap.set_bad("lightgrey")

# # Values below -800
# cmap.set_under("yellow")

# # Values above -200
# cmap.set_over("purple")

# hex_colors = ['#acc993', '#e3eb75', '#fcde56', '#fca03d', '#f56325', '#e81014']
# hex_colors = hex_colors[::-1]
# colors = np.array([matplotlib.colors.to_rgba(c) for c in hex_colors])

# cmap = matplotlib.colors.ListedColormap(colors)

fig, ax = plt.subplots(figsize=(8.27, 11.69))

ax.tick_params(
    axis="both",
    which="both",
    labelbottom=False,
    labelleft=False,
    bottom=False,
    left=False,
)

ax.set_xlim([xmin, xmax])
ax.set_ylim([ymin, ymax])

# cb = data.plot(
#     cmap=cmap,
#     ax=ax,
#     levels=levels,
#     add_labels=False,
#     add_colorbar=False,
# )
im = data.plot(
    ax=ax,
    cmap=cmap,
    norm=norm,
    add_labels=False,
    add_colorbar=False,
)

provinces.boundary.plot(ax=ax, lw=0.5, color="black")

ax.set_title("Potential Yield 2014 - WOFOST Classes")

cbar_ax = fig.add_axes([0.95, 0.2, 0.04, 0.6])  # Left, bottom, width, height.
cbar = fig.colorbar(
    im,
    cax=cbar_ax,
    boundaries=levels,
    ticks=levels,
    extend="max",
    orientation="vertical",
)
cbar.set_label("Potential Yield (kg/ha/year)", fontsize=12)


# plt.show()
plt.savefig(
    r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/fao vergelijking/img/diff_potYld_actyld_agricom.png",
    # r"c:/Users/reusen/OneDrive - Stichting Deltares/Documents/effectmodule-landbouw/img/PotYld_2014_old.png",
    bbox_inches="tight",
    dpi=300,
)
