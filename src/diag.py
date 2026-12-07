from pathlib import Path

import pandas as pd

path = Path(
    "P:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/05_model_interim/"
    "REF2017BP18_split_wofost_fao.csv"
)

df = pd.read_csv(path)

keys = ["Crop", "Area", "Year"]

duplicate_counts = (
    df.groupby(keys)
    .size()
    .reset_index(name="count")
    .query("count > 1")
)

print("\nDuplicate combinations by crop:")
print(
    duplicate_counts.groupby("Crop")
    .agg(
        combinations=("count", "size"),
        maximum_occurrences=("count", "max"),
    )
    .to_string()
)