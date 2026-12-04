import imod
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import numpy as np
import matplotlib

file = r"p:/archivedprojects/11210362-dpzw-basisprognoses/bp-zw-24/postprocessed/REF2028/REF2028a/Tpot_20140101000000.asc"
# Read raster
data = imod.rasterio.open(file)

# Remove singleton dimensions if present
data = data.squeeze()

path_to_sea_raster = r"n:/Projects/11210000/11210356/F. Other information/004 Informatie WBS_Hoogvliet/Grondwateroverlast/Analyse oude deltascenarios/data/2-interim/zee_raster.nc"
sea_raster = xr.open_dataarray(path_to_sea_raster)
sea_raster = sea_raster.interp_like(data)

data = data.where(sea_raster.isnull())

#######################################################
# the plot
#######################################################

path_to_provinces_shapefile = "p:/11207812-somers-ontwikkeling/1-data/1-external/Bestuurlijke_grenzen/provincial_boundaries_2025.shp"
provinces = gpd.read_file(path_to_provinces_shapefile)

xmin, ymin, xmax, ymax = (0.0, 300000.0, 281000.0, 625000.0)

# levels = [0, 0.5, 1, 2, 5, 10]
levels = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]

colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(levels) + 1))
# c_rgba = matplotlib.colors.to_rgba("lightgrey")
# colors = np.vstack((colors, c_rgba))

cmap = matplotlib.colors.ListedColormap(colors)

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

cb = data.plot(
    cmap=cmap, ax=ax, levels=levels, add_labels=False, add_colorbar=False
)
# cb = summer_freeboard.plot(ax=ax, add_labels=False, add_colorbar=False)

provinces.boundary.plot(ax=ax, lw=0.5, color="black")

ax.set_title("Tpot 2014")

cbar_ax = fig.add_axes([0.95, 0.2, 0.04, 0.6])  # Left, bottom, width, height.
cbar = fig.colorbar(cb, cax=cbar_ax, extend="both", orientation="vertical")
# cbar.set_label("Veendikte (m)", fontsize=12)

# plt.show()
plt.savefig(
    r"c:/Users/reusen/OneDrive - Stichting Deltares/Documents/effectmodule-landbouw/img/Tpot_2014_old.png",
    bbox_inches="tight",
    dpi=300,
)
