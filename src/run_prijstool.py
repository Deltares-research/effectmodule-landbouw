# %%
from pathlib import Path

import pandas as pd

import utils
from processing.prijstool.model import Prijstool


def main(snakemake) -> None:
    """
    Run the Prijstool economic impact calculations.

    Loads the reference and scenario crop data, elasticity data,
    and crop prices, initialises the Prijstool model, runs the
    calculations, and writes the model outputs.

    Parameters
    ----------
    snakemake
        Snakemake object containing the input files, output files,
        and parameters required by the workflow.
    """

    # load crop data
    cropdata_split_ref = pd.read_csv(snakemake.input.cropdata_split_ref_fn, index_col=0)
    cropdata_split_sce = pd.read_csv(snakemake.input.cropdata_split_sce_fn, index_col=0)

    # from pathlib import Path

    # output_file = Path(
    #     r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data"
    #     r"\grassland_troubleshooting\droogtederving_dropdata_split_grasland_kg_ha.csv"
    # )

    # grasland = cropdata_split_sce[cropdata_split_sce["Crop"].isin([1.0, 1001, 1002, 1003, 1004, 1005])]

    # grasland_df = grasland.to_dataframe(
    #     name="droogtederving_kg"
    # )

    # grasland_df.to_csv(output_file)

    prijstool_elasticity = pd.read_csv(snakemake.input.elasticity_fn, index_col=0)
    prijstool_elasticity = prijstool_elasticity.drop("gewashoofd").astype(float)

    crop_prices = pd.read_csv(
        snakemake.input.crop_prices_fn,
        skiprows=[0, 2],
        index_col=0,
    )

    # Rename the region number column
    crop_prices = crop_prices.rename(
        columns={"Unnamed: 2": "regio_nummer"}
    )

    # Remove explanatory columns
    crop_prices = crop_prices.drop(
        columns=["Unnamed: 22", "Prijspeil"],
        errors="ignore",
    )

    prijstool = Prijstool(
        prijstool_elasticity,
        crop_prices,
        cropdata_split_sce.copy(),
        cropdata_split_ref.copy(),
        snakemake.params,
    )

    prijstool.run()
    prijstool.save_output(snakemake.output)
    
    # %%


if "snakemake" not in globals():
    snakefile = Path(__file__).parent.parent / "workflows" / "wf_landbouw_test.smk"
    snakemake = utils.read_snakemake_rule(snakefile, name="run_prijstool")

main(snakemake)
