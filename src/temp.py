from pathlib import Path

import imod
import numpy as np
import pandas as pd

FAO_LGN_CLASSES = [6, 7, 9, 10, 21]


def main():
    old_file = Path(
        "p:/archivedprojects/11210362-dpzw-basisprognoses/"
        "bp-zw-24/postprocessed/REF2028/REF2028a/"
        "Tpot_20140101000000.asc"
    )

    new_file = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/02_preprocessed/LHM_4.3.3/"
        "metaswap/fao/msw_Tpot/msw_Tpot_2014.asc"
    )

    lgn_file = Path(
        "p:/doorontwikkeling-dpzw-effectmodule/"
        "Landbouw/Data/01_raw/LHM_4.3.3/"
        "spatial/LGN/LGN250.IDF"
    )

    old = imod.rasterio.open(old_file).squeeze()
    new = imod.rasterio.open(new_file).squeeze()
    lgn = imod.idf.open(lgn_file).squeeze()

    # Remove extreme NoData values
    old = old.where(abs(old) < 1e37)
    new = new.where(abs(new) < 1e37)

    # Align to the new Tpot grid
    old = old.sel(x=new.x, y=new.y)
    lgn = lgn.sel(x=new.x, y=new.y)

    # Load once
    old = old.compute()
    new = new.compute()
    lgn = lgn.compute()

    valid_both = np.isfinite(old) & np.isfinite(new)

    results = []

    for crop in FAO_LGN_CLASSES:
        mask = (lgn == crop) & valid_both

        old_values = old.where(mask).values
        new_values = new.where(mask).values

        old_values = old_values[np.isfinite(old_values)]
        new_values = new_values[np.isfinite(new_values)]

        if len(old_values) == 0:
            continue

        results.append(
            {
                "LGN": crop,
                "Cells": len(old_values),
                "Old mean": np.mean(old_values),
                "New mean": np.mean(new_values),
                "Old median": np.median(old_values),
                "New median": np.median(new_values),
                "Old min": np.min(old_values),
                "New min": np.min(new_values),
                "Old max": np.max(old_values),
                "New max": np.max(new_values),
                "Mean difference (%)": (
                    (np.mean(new_values) - np.mean(old_values))
                    / abs(np.mean(old_values))
                    * 100
                ),
            }
        )

    comparison = pd.DataFrame(results)

    print("\nAnnual Tpot comparison by LGN class")
    print(comparison.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
