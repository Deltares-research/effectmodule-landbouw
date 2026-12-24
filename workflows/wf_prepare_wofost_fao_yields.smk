"""
Snakemake workflow for preparing WOFOST and FAO model inputs.

Processing chain
----------------
1. Prepare annual MetaSWAP Tact/Tpot data.
2. Calculate FAO yields.
3. Process WOFOST yields and drought damage.
4. Combine WOFOST and FAO yields.

The final outputs are used by the Effectmodule Landbouw.
"""

from pathlib import Path


# --------------------------------------------------
# Configuration
# --------------------------------------------------

configfile: "config/config.yaml"

START_YEAR = 2014
END_YEAR = 2025

YEARS = list(range(START_YEAR, END_YEAR + 1))

DATA_ROOT = Path(
    "P:/doorontwikkeling-dpzw-effectmodule/Landbouw/Data"
)

PREPROCESSED = DATA_ROOT / "02_preprocessed/LHM_4.3.3"
PROCESSED = DATA_ROOT / "03_processed/LHM_4.3.3"
MODEL_INPUT = DATA_ROOT / "04_model_input/LHM_4.3.3"

FAO_PREPROCESSED = PREPROCESSED / "fao/metaswap"
FAO_PROCESSED = PROCESSED / "fao"
WOFOST_PROCESSED = PROCESSED / "wofost"
COMBINED = MODEL_INPUT / "wofost_fao"


# --------------------------------------------------
# Final targets
# --------------------------------------------------

rule all:
    input:
        str(COMBINED / f"potentiele_opbrengst_{START_YEAR}_{END_YEAR}_kgha.nc"),
        str(COMBINED / f"actuele_opbrengst_{START_YEAR}_{END_YEAR}_kgha.nc"),
        str(COMBINED / f"actuele_opbrengst_droog_{START_YEAR}_{END_YEAR}_kgha.nc"),


# --------------------------------------------------
# Step 1: Prepare MetaSWAP inputs for FAO
# --------------------------------------------------

rule prepare_metaswap_tact_tpot:
    input:
        # Add the original MetaSWAP input files here
        # Example:
        # "P:/.../metaswap/tact.nc",
        # "P:/.../metaswap/tpot.nc",
    output:
        touch(str(FAO_PREPROCESSED / "metaswap_preparation.done"))
    shell:
        """
        python src/prepare_metaswap_tact_tpot.py
        """


# --------------------------------------------------
# Step 2: Calculate FAO yields
# --------------------------------------------------

rule prepare_fao_yields:
    input:
        rules.prepare_metaswap_tact_tpot.output
    output:
        expand(
            str(FAO_PROCESSED / "potentiele_opbrengst_{year}.idf"),
            year=YEARS,
        ),
        expand(
            str(FAO_PROCESSED / "actuele_opbrengst_{year}.idf"),
            year=YEARS,
        ),
    shell:
        """
        python src/prepare_fao_yields.py
        """


# --------------------------------------------------
# Step 3: Process WOFOST yields
# --------------------------------------------------

rule prepare_wofost_yields:
    input:
        # Add original WOFOST files here
    output:
        expand(
            str(WOFOST_PROCESSED / "referentieopbrengst/referentieopbrengst_{year}_kgha.idf"),
            year=YEARS,
        ),
        expand(
            str(WOFOST_PROCESSED / "actuele_opbrengst/actuele_opbrengst_{year}_kgha.idf"),
            year=YEARS,
        ),
        expand(
            str(WOFOST_PROCESSED / "dam_dry/dam_dry_{year}_kgha.idf"),
            year=YEARS,
        ),
    shell:
        """
        python src/prepare_wofost_yields.py
        """


# --------------------------------------------------
# Step 4: Combine WOFOST and FAO yields
# --------------------------------------------------

rule combine_fao_wofost_yields:
    input:
        rules.prepare_fao_yields.output,
        rules.prepare_wofost_yields.output,
    output:
        str(COMBINED / f"potentiele_opbrengst_{START_YEAR}_{END_YEAR}_kgha.nc"),
        str(COMBINED / f"actuele_opbrengst_{START_YEAR}_{END_YEAR}_kgha.nc"),
        str(COMBINED / f"actuele_opbrengst_droog_{START_YEAR}_{END_YEAR}_kgha.nc"),
    shell:
        """
        python src/combine_fao_wofost_yields.py
        """