import numpy as np
import xarray as xr
import imod

# old = imod.rasterio.open(r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\03_processed\LHM_4.3.3\fao\actuele_opbrengst_2014.asc")
# new = imod.rasterio.open(r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\Archive\FAO schades\actuele_opbrengst_2014_archive.asc")
old = imod.rasterio.open(r"p:\archivedprojects\11210362-dpzw-basisprognoses\bp-zw-24\postprocessed\REF2028\REF2028a\Tpot_20140101000000.asc")
new = imod.rasterio.open(r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\02_preprocessed\LHM_4.3.3\metaswap\fao\msw_Tpot\msw_Tpot_2014.asc")

print("Old shape:", old.shape)
print("New shape:", new.shape)

print("X coordinates equal:", old.x.equals(new.x))
print("Y coordinates equal:", old.y.equals(new.y))

print("Old resolution:", old.dx.values, old.dy.values)
print("New resolution:", new.dx.values, new.dy.values)

for name, data in {"Old": old, "New": new}.items():
    print(f"\n{name}")
    print("X:", data.x.min().item(), data.x.max().item())
    print("Y:", data.y.min().item(), data.y.max().item())

old = old.squeeze(drop=True)

print(old.dims)
print(old.shape)

old_aligned = old.sel(
    x=new.x,
    y=new.y,
)

print("Old aligned:", old_aligned.shape)
print("New:", new.shape)

print("X equal:", old_aligned.x.equals(new.x))
print("Y equal:", old_aligned.y.equals(new.y))

old_aligned = old_aligned.compute()
new = new.compute()

valid_both = (
    np.isfinite(old_aligned)
    & np.isfinite(new)
)

difference = (
    new - old_aligned
).where(valid_both)

print("Valid cells in both:", valid_both.sum().item())

print("Mean absolute difference:", abs(difference).mean().item())
print("Median absolute difference:", abs(difference).median().item())
print("Maximum absolute difference:", abs(difference).max().item())

valid_ratio = (
    valid_both
    & (old_aligned != 0)
)

ratio = (
    new / old_aligned
).where(valid_ratio)

print("Median new/old ratio:", ratio.median().item())
print("Mean new/old ratio:", ratio.mean().item())

print("Old NaNs:", old_aligned.isnull().sum().item())
print("New NaNs:", new.isnull().sum().item())

print(
    "Valid only in old:",
    (old_aligned.notnull() & new.isnull()).sum().item(),
)

print(
    "Valid only in new:",
    (old_aligned.isnull() & new.notnull()).sum().item(),
)

print("Done")
# new_aligned = new.sel(
#     x=old.x,
#     y=old.y,
# )

# print("Shapes:")
# print(old.shape)
# print(new_aligned.shape)

# print("Coordinates equal:")
# print(old.x.equals(new_aligned.x))
# print(old.y.equals(new_aligned.y))


# old = old.compute()
# new_aligned = new_aligned.compute()

# valid_both = (
#     np.isfinite(old)
#     & np.isfinite(new_aligned)
# )

# difference = (
#     new_aligned - old
# ).where(valid_both)

# print("Valid cells in both:", valid_both.sum().item())

# print("Mean absolute difference:",
#       abs(difference).mean().item())

# print("Maximum absolute difference:",
#       abs(difference).max().item())

# print("Old NaNs:", old.isnull().sum().item())
# print("New NaNs:", new_aligned.isnull().sum().item())

# print(
#     "Mean absolute sum (sign-flip check):",
#     abs(new_aligned + old)
#     .where(valid_both)
#     .mean()
#     .item(),
# )


# valid_ratio = (
#     np.isfinite(old)
#     & np.isfinite(new_aligned)
#     & (old != 0)
# )

# ratio = (
#     new_aligned / old
# ).where(valid_ratio)

# print("Median ratio:", ratio.median().item())
# print("Mean ratio:", ratio.mean().item())
# print("Min ratio:", ratio.min().item())
# print("Max ratio:", ratio.max().item())

# print("Grid identical:")
# print(old.x.equals(new.x))
# print(old.y.equals(new.y))

# print("NoData cells:")
# print("Old:", old.isnull().sum().compute().item())
# print("New:", new.isnull().sum().compute().item())

# valid = old.notnull() & new.notnull()

# difference = (new - old).where(valid)

# print("Mean absolute difference:")
# print(abs(difference).mean().compute().item())

# print("Maximum absolute difference:")
# print(abs(difference).max().compute().item())

# print("Mean absolute sum (sign-flip check):")
# print(abs(new + old).where(valid).mean().compute().item())