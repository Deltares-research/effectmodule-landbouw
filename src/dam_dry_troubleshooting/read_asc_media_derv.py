from pathlib import Path

import imod
import numpy as np
import pandas as pd
import rioxarray

# path_data = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/05_model_interim/median_masked_derv_wofost_fao.asc")
path_data = Path("p:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data/grassland_troubleshooting/median_loss.asc")

path_lgn = Path(
    "p:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/01_raw/LHM_4.3.3/spatial/LGN/LGN250.IDF"
)

# Load land use
lgn = imod.idf.open(path_lgn)

data = imod.rasterio.open(path_data)

# Align LGN to the WOFOST grid
lgn_ext = lgn.sel(
    x=data.x,
    y=data.y,
)

# Select grassland cells (LGN 1)
lgn_grassland = lgn_ext == 1

# Count grassland cells
n_cells = lgn_grassland.sum().compute().item()

# Calculate area per cell (hectares)
cell_area_ha = abs(
    lgn_ext.dx.item() * lgn_ext.dy.item()
) / 10_000

# Calculate total grassland area
total_area_ha = n_cells * cell_area_ha

print(f"Grassland cells: {n_cells:,}")
print(f"Cell area: {cell_area_ha:.2f} ha")
print(f"Total grassland area: {total_area_ha:,.2f} ha")

# Select grassland (LGN 1)
grassland = data.where(lgn_ext == 1)

# --------------------------------------------------
# Grassland yield-loss diagnostics
# --------------------------------------------------

grassland = grassland.compute()

# Select only valid grassland values
values = grassland.values
values = values[np.isfinite(values)]

print("\n--- GRASSLAND YIELD-LOSS DIAGNOSTICS ---")

# General statistics
print(f"Valid cells: {len(values):,}")
print(f"Minimum: {values.min():.4f}")
print(f"Maximum: {values.max():.4f}")
print(f"Mean: {values.mean():.4f}")
print(f"Median: {np.median(values):.4f}")
print(f"Standard deviation: {values.std():.4f}")

# Count zero and near-zero values
print("\n--- ZERO AND NEAR-ZERO VALUES ---")

thresholds = [0, 0.01, 0.1, 1, 10, 100, 500, 1000]

for threshold in thresholds:

    if threshold == 0:
        count = np.sum(values == 0)
    else:
        count = np.sum(np.abs(values) <= threshold)

    percentage = count / len(values) * 100

    print(
        f"|value| <= {threshold:>7}: "
        f"{count:>8,} cells "
        f"({percentage:6.2f}%)"
    )

# Distribution
print("\n--- PERCENTILES ---")

for percentile in [1, 5, 10, 25, 50, 75, 90, 95, 99]:

    value = np.percentile(values, percentile)

    print(
        f"P{percentile:02d}: {value:,.4f}"
    )


print("\n--- VALUE CATEGORIES ---")

print("Negative:", np.sum(values < 0))
print("Exactly zero:", np.sum(values == 0))
print("Positive:", np.sum(values > 0))

print(
    "Between 0 and 1:",
    np.sum((values > 0) & (values <= 1)),
)

print(
    "Between 1 and 100:",
    np.sum((values > 1) & (values <= 100)),
)

print(
    "Above 1000:",
    np.sum(values > 1000),
)

total_grassland_cells = (
    lgn_ext == 1
).sum().compute().item()

valid_grassland_cells = len(values)

print("\n--- MISSING DATA ---")

print(f"Total LGN 1 cells: {total_grassland_cells:,}")
print(f"Valid yield-loss cells: {valid_grassland_cells:,}")

print(
    "Missing grassland cells:",
    total_grassland_cells - valid_grassland_cells,
)

# grassland.rio.to_raster(r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\grassland_troubleshooting\median_loss_grassland.tif")

# read regions
regions = rioxarray.open_rasterio(r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\grassland_troubleshooting\region.tif")

regions_ext = regions.sel(
    x=data.x,
    y=data.y,
)

# Remove the singleton band dimension
regions_ext = regions_ext.squeeze("band", drop=True)

# Find all valid region numbers
region_numbers = np.unique(
    regions_ext.values[
        np.isfinite(regions_ext.values)
    ]
)

results = []

for region in region_numbers:

    # Select grassland cells within this region
    region_data = grassland.where(
        regions_ext == region
    )

    # Calculate mean yield reduction
    mean = region_data.mean(
        dim=("y", "x"),
        skipna=True,
    ).compute().item()

    results.append({
        "Region": int(region),
        "Mean yield reduction (kg/ha)": mean,
    })

# Create a DataFrame
regional_means = pd.DataFrame(results)

print(regional_means)


print("Done!")