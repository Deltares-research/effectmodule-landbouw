import pandas as pd

df = pd.read_csv(
    "P:/doorontwikkeling-dpzw-effectmodule/"
    "Landbouw/Data/05_model_interim/"
    "REF2017BP18_split_wofost_fao.csv"
)

potatoes = df[df["Crop"].isin([301, 302, 303])]

print(
    potatoes[
        [
            "Crop",
            "Area",
            "Year",
            "areaal",
            "act_opbrengst",
            "pot_opbrengst",
        ]
    ]
    .sort_values(["Area", "Year", "Crop"])
    .head(30)
    .to_string(index=False)
)
