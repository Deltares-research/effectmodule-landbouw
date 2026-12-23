from pathlib import Path

import imod
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np

path_mediane_derving = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/05_model_interim/median_masked_derv_wofost_fao.asc")
path_lgn = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/04_model_input/LHM_4.3.3/spatial/lgn/LGN250.asc")

mediane_derving = imod.rasterio.open(path_mediane_derving).squeeze()
lgn = imod.rasterio.open(path_lgn).squeeze()

# Align LGN to the ASCII raster
lgn_ext = lgn.sel(
    x=mediane_derving.x,
    y=mediane_derving.y,
)

grassland_mediane_derving = mediane_derving.where(lgn_ext == 1)

#######################################################
# some diagnostics
#######################################################

grassland_mediane_derving = grassland_mediane_derving.compute()

print("Minimum:", grassland_mediane_derving.min().item())
print("Maximum:", grassland_mediane_derving.max().item())
print("Mean:", grassland_mediane_derving.mean().item())
print("Median:", grassland_mediane_derving.median().item())
print("NaN cells:", grassland_mediane_derving.isnull().sum().item())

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

# levels = [0, 100_000, 200_000, 300_000, 400_000, 500_000, 600_000, 700_000]
# levels = [0, 20_000, 40_000, 60_000, 80_000, 100_000]
levels = [0, 500, 1_000, 1_500, 2_000, 2_500, 3_000]  # , 40_000]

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
im = grassland_mediane_derving.plot(
    ax=ax,
    cmap=cmap,
    norm=norm,
    add_labels=False,
    add_colorbar=False,
)

provinces.boundary.plot(ax=ax, lw=0.5, color="black")

ax.set_title("Median yield loss")

cbar_ax = fig.add_axes([0.95, 0.2, 0.04, 0.6])  # Left, bottom, width, height.
cbar = fig.colorbar(
    im,
    cax=cbar_ax,
    boundaries=levels,
    ticks=levels,
    extend="max",
    orientation="vertical",
)
cbar.set_label("Median yield loss (kg/ha)", fontsize=12)


# plt.show()
plt.savefig(
    r"p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/grassland_troubleshooting/grassland_mediane_derving_wofost.png",
    bbox_inches="tight",
    dpi=300,
)