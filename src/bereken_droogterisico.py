# %%
from pathlib import Path

import numpy as np
import pandas as pd

import utils
from processing.prijstool.model import Prijstool


# %%
def get_hypothetical_median_year_data(cropdata: pd.DataFrame) -> pd.DataFrame:
    """
    Selects the year with the median 'act_opbrengst' for each crop and area combination.

    Parameters
    ----------
    cropdata : pd.DataFrame
        DataFrame containing crop data with columns 'Crop', 'Area', 'Year',
        'act_opbrengst', and other relevant columns.

    Returns
    -------
    pd.DataFrame
        DataFrame with the median year data for each crop and area combination.
    """
    cropdata = cropdata.copy()

    # Drop the 'Scenario' column as it is not needed for median calculation
    cropdata = cropdata.drop("Scenario", axis=1)

    median_rows = []
    # Group by 'Crop' and 'Area' to calculate median for each group
    for (crop, area), group in cropdata.groupby(["Crop", "Area"]):
        # Calculate the median value of 'act_opbrengst' for the group
        median_yield = group["act_opbrengst"].median()

        # Find the year with 'act_opbrengst' value closest to the median
        median_row_index = (group["act_opbrengst"] - median_yield).abs().idxmin()
        median_row = group.loc[median_row_index]

        median_rows.append(median_row)

    # Concatenate the list of median year data into a DataFrame
    medyear_cropdata_df = pd.concat(median_rows, axis=1).T
    # Drop the 'Year' column and convert data to float
    medyear_cropdata_df = medyear_cropdata_df.drop("Year", axis=1).astype(float)
    # Add 'derv_opbrengst' column with value 0 and 'Year' column with value 'med'
    medyear_cropdata_df["derv_opbrengst"] = 0
    medyear_cropdata_df["Year"] = "med"

    return medyear_cropdata_df


def calculate_median_welfare(
    median_data: pd.DataFrame,
) -> pd.Series:
    """
    Calculate median-scenario welfare per crop and area.

    Parameters
    ----------
    median_data : pd.DataFrame
        Prijstool output for the hypothetical median scenario.

    Returns
    -------
    pd.Series
        Mean total welfare change per crop and area.
    """
    median_welfare = (
        median_data["verandering totale welvaart"].groupby(["Crop", "Area"]).mean()
    )

    return median_welfare


def calculate_drought_risk(
    prijstool_output_sce: pd.DataFrame, median_welfare: pd.Series
) -> tuple[pd.Series, pd.Series]:
    """
    Bereken droogterisico op basis van prijstool output en mediane data.

    Parameters
    ----------
    prijstool_output_sce : pd.DataFrame
        Output van de prijstool voor een scenario.
    median_welfare : pd.Series
        Median-scenario welfare per crop and area.

    Returns
    -------
    mean_W_sce : pd.Series
        Gemiddelde verandering in totale welvaart per gewas en gebied.
    drought_risk : pd.Series
        Berekend droogterisico per gewas en gebied.
    """

    W_sce = prijstool_output_sce["verandering totale welvaart"]
    mean_W_sce = W_sce.groupby(["Crop", "Area"]).mean()
    drought_risk = mean_W_sce - median_welfare
    return mean_W_sce, drought_risk


def calculate_t20(damage_series: pd.Series) -> float:
    """
    Bereken droogteschade van een T20 jaar.

    Parameters
    ----------
    damage_series : pd.Series
        Input series met de droogteschade voor de complete tijdreeks

    Returns
    -------
    float
        Droogteschade van een T20 jaar.
    """
    # Sorteer de schadewaarden van klein naar groot
    sorted_damage = damage_series.sort_values(ascending=False)

    # Rank de jaren (hoogste schade krijgt de laagste rank)
    ranks = sorted_damage.rank(method="first", ascending=True)

    # Bepaal de herhalingstijd
    n = len(damage_series)
    return_periods = (n + 1) / ranks

    # merge return periods and damage
    merged = pd.concat(
        [damage_series, return_periods], axis=1, keys=["schade", "herhalingstijd"]
    ).sort_values("herhalingstijd", ascending=True)

    # interpolate where return period is 20
    t20 = np.interp(20, merged["herhalingstijd"], merged["schade"])
    return t20


def calculate_t20_drought_risk(
    prijstool_output_sce: pd.DataFrame, median_welfare: pd.Series
) -> tuple[pd.Series, pd.Series]:
    """
    Bereken droogterisico op basis van prijstool output en mediane data.

    Parameters
    ----------
    prijstool_output_sce : pd.DataFrame
        Output van de prijstool voor een scenario.
    median_welfare : pd.Series
        Median-scenario welfare per crop and area.

    Returns
    -------
    t20_welfare_sce : pd.Series
        Gemiddelde verandering in totale welvaart per gewas en gebied voor de T20-situatie.
    drought_risk : pd.Series
        Berekend droogterisico per gewas en gebied.
    """

    W_sce = prijstool_output_sce["verandering totale welvaart"]
    t20_welfare_sce = W_sce.groupby(["Crop", "Area"]).apply(calculate_t20)
    drought_risk = t20_welfare_sce - median_welfare
    return t20_welfare_sce, drought_risk


def main(snakemake) -> None:
    """
    Calculate mean and T20 drought risk for the agricultural scenario.

    Workflow:
    Loads Prijstool input and output data, constructs a hypothetical median
    production scenario, runs the Prijstool for that scenario, calculates
    mean and T20 drought risk, and writes the results to Excel.

    Parameters
    ----------
    snakemake
        Snakemake object containing the input files, output files,
        and parameters required by the workflow.
    """

    Prijstool_elasticity = pd.read_csv(snakemake.input.elasticity_fn, index_col=0)
    Prijstool_elasticity = Prijstool_elasticity.drop("gewashoofd").astype(float)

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
    
    prijstool_output_sce = pd.read_csv(
        snakemake.input.sce_output_fn, index_col=[0, 1, 2], sep=";", decimal=","
    )

    cropdata_split_sce = pd.read_csv(snakemake.input.cropdata_split_sce_fn, index_col=0)
    cropdata_split_ref = pd.read_csv(snakemake.input.cropdata_split_ref_fn, index_col=0)

    # %%
    # calculate droogterisico voor scenario
    # select the year with the median act_opbrengst for each area and crop
    medyear_cropdata_sce = get_hypothetical_median_year_data(cropdata_split_sce)

    p_A_med = Prijstool(
        Prijstool_elasticity,
        crop_prices,
        medyear_cropdata_sce.copy(),
        cropdata_split_ref.copy(),
        snakemake.params,
    )
    p_A_med.run()

    median_welfare = calculate_median_welfare(p_A_med.comb1_df)

    _, droogte_risico_sce = calculate_drought_risk(prijstool_output_sce, median_welfare)
    _, droogte_risico_sce_T20 = calculate_t20_drought_risk(
        prijstool_output_sce, median_welfare
    )

    # %%
    # print(WE_totaal, WE_niet_droogte, toename_droogterisico, WE_landgebruik, WE_klimaat_beregening, WE_klimaat_T_CO2)
    # Voeg resultaten toe aan een DataFrame
    resultaten_df = pd.DataFrame(
        {
            "Droogterisico": droogte_risico_sce,
            "Droogterisico_T20": droogte_risico_sce_T20,
        }
    )

    # Opslaan naar een CSV-bestand
    resultaten_df.to_excel(snakemake.output.droogterisico_fn)

    # %%


if "snakemake" not in globals():
    snakefile = Path(__file__).parent.parent / "workflows" / "wf_landbouw_test.smk"
    snakemake = utils.read_snakemake_rule(snakefile, name="bereken_droogterisico")

main(snakemake)
