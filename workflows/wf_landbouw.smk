configfile: "config/config.yaml"

from pathlib import Path
# from itertools import product
# from utils import get_prijstool_option_runs

#basis mappen
basefolder = Path(config["paths"]["basefolder"])
agricom_folder = basefolder / 'Agricom_runZ1/output_AGRICOM'

localfolder = Path(config["paths"]["localfolder"])
inputfolder = localfolder / '04_model_input'
interimfolder = localfolder / '05_model_interim'
outputfolder = localfolder / '06_model_output'

# inputfolder = localfolder / 'Invoer'
# interimfolder = localfolder / 'Interim_new'
# outputfolder = localfolder / 'Output_new'

ref_scenario = config["scenarios"]["reference"]
scenario = ref_scenario
subscenario = ref_scenario

lhm_version = "LHM_4.3.3"
   
# [prepare_median_input]
# [input]
# prepare_median_input_pot_data_fn = inputfolder / ref_scenario / 'PotYld.nc'
# prepare_median_input_act_data_fn = inputfolder / ref_scenario / 'ActYld.nc'
prepare_median_input_pot_data_fn = inputfolder / lhm_version / 'wofost_fao/potentiele_opbrengst_2014_2025_kgha.nc'
prepare_median_input_act_data_fn = inputfolder / lhm_version / 'wofost_fao/actuele_opbrengst_droog_2014_2025_kgha.nc'

# prepare_median_input_lgn_fn = agricom_folder / f'{ref_scenario}/grids/landgebruik.asc'
prepare_median_input_lgn_fn = inputfolder / lhm_version / 'spatial/lgn/LGN250.asc'

# [params]
lgn_landbouwgewassen = config["prepare_median_input"]["lgn_landbouwgewassen"]
# [output]
prepare_median_input_act_med_fn = interimfolder / 'median_masked_ActYld_wofost_fao.asc'
prepare_median_input_derv_med_fn = interimfolder / 'median_masked_derv_wofost_fao.asc'
# [script]
prepare_median_input_script = '../src/prepare_input_data.py'

# [run_prijstool_preprocessing]
# [input]
run_prijstool_preprocessing_sub_crops_fn = inputfolder / "static_inputs/crop_splitting/Split_crop_regions.csv"
run_prijstool_preprocessing_landgebruik_ref_fn = inputfolder / lhm_version / 'spatial/lgn/LGN250.asc'
run_prijstool_preprocessing_areaalasc_ref_fn = inputfolder / lhm_version / 'spatial/uopp/UOPP.asc'
run_prijstool_preprocessing_potASC_combi_fn = inputfolder / lhm_version / 'wofost_fao/potentiele_opbrengst_2014_2025_kgha.nc'
run_prijstool_preprocessing_act_dry_ASC_combi_fn = inputfolder / lhm_version / 'wofost_fao/actuele_opbrengst_droog_2014_2025_kgha.nc'
# run_prijstool_preprocessing_arbdASC_fn = inputfolder / 'static_inputs/scenarios' /scenario / 'arbeidskosten_extended_annual.nc'
run_prijstool_preprocessing_arbdASC_fn = inputfolder / lhm_version / 'irrigation/arbeidskosten_2014_2025.nc'
# run_prijstool_preprocessing_enrgASC_fn = inputfolder / 'static_inputs/scenarios' /scenario / 'energiekosten_extended_annual.nc'
run_prijstool_preprocessing_enrgASC_fn = inputfolder / lhm_version / 'irrigation/energiekosten_2014_2025.nc'
run_prijstool_preprocessing_landgebruik_fn = inputfolder / lhm_version / 'spatial/lgn/LGN250.asc'
run_prijstool_preprocessing_areaalasc_fn = inputfolder / lhm_version / 'spatial/uopp/UOPP.asc'
# [param]
data_options = config["settings"]["data_options"]
calc = config["settings"]["calc"]
# [output]
run_prijstool_preprocessing_cropdata_fn = interimfolder / f'{scenario}_wofost_fao.csv'
run_prijstool_preprocessing_cropdata_split_fn = interimfolder / f'{subscenario}_split_wofost_fao.csv'
# [script]
run_prijstool_preprocessing_script = '../src/prijstool_preprocessing.py'

# [run_prijstool]
# [input]
run_prijstool_elasticity_fn = inputfolder / 'static_inputs/economics/Prijstool_invoer_elasticity_2026-12-16.csv'
run_prijstool_crop_prices_fn = inputfolder / 'static_inputs/economics/Crop_prices_regions_2026-12-16.csv'
run_prijstool_cropdata_split_ref_fn = interimfolder / f'{subscenario}_split_wofost_fao.csv'
# [output]
run_prijstool_outnam1_fn = interimfolder / f'{subscenario}-resdroogte_wofost_fao.csv'
run_prijstool_twpaynam_fn = interimfolder / f'{subscenario}-totperarea-year_wofost_fao.csv'
run_prijstool_twpcyfil_fn = interimfolder / f'{subscenario}-totpercrop-year_wofost_fao.csv'
run_prijstool_twpcafil_fn = interimfolder / f'{subscenario}-totpercrop-area_wofost_fao.csv'
# [script]
run_prijstool_script = '../src/run_prijstool.py'

# [uitsplitsing_welvaart]
# [output]
droogterisico_fn = outputfolder / f'{subscenario}_droogterisico_wofost_fao.xlsx'
# [script]
uitsplitsing_welvaart_script = '../src/bereken_droogterisico.py'

# [risico_hoofdregio]
# [input]
risico_subregio_fn =inputfolder / 'static_inputs/regions/ZW_deelregios.shp'
risico_hoofdregio_fn =inputfolder / 'static_inputs/regions/ZW_hoofdregios.shp'
# [output]
risico_hoofdregio_droogterisico_hoofdregios_fn = outputfolder / f'{subscenario}_droogterisico_hoofdregios_wofost_fao.xlsx'
# [script]
risico_hoofdregio_script = '../src/aggregeer_hoofdregios.py'

rule all:
    input:
        risico_hoofdregio_droogterisico_hoofdregios_fn

rule prepare_median_input:
    input:
        pot_data_fn = prepare_median_input_pot_data_fn,
        act_data_fn = prepare_median_input_act_data_fn,
        path_DPZW_regio = risico_subregio_fn,
        lgn_fn = prepare_median_input_lgn_fn
    params:
        lgn_landbouwgewassen = lgn_landbouwgewassen
    output:
        act_med_fn = prepare_median_input_act_med_fn,
        derv_med_fn = prepare_median_input_derv_med_fn
    script:
        prepare_median_input_script

rule run_prijstool_preprocessing:
    input:
        sub_crops_fn = run_prijstool_preprocessing_sub_crops_fn,
        Yldactdry_med_combi_fn = prepare_median_input_act_med_fn,
        Dervactdry_med_combi_fn = prepare_median_input_derv_med_fn,
        landgebruik_ref_fn = run_prijstool_preprocessing_landgebruik_ref_fn,
        areaalasc_ref_fn = run_prijstool_preprocessing_areaalasc_ref_fn,
        risico_subregio_fn = risico_subregio_fn,
        potASC_combi_fn = run_prijstool_preprocessing_potASC_combi_fn,
        act_dry_ASC_combi_fn = run_prijstool_preprocessing_act_dry_ASC_combi_fn,
        arbdASC_fn = run_prijstool_preprocessing_arbdASC_fn,
        enrgASC_fn = run_prijstool_preprocessing_enrgASC_fn,
        landgebruik_fn = run_prijstool_preprocessing_landgebruik_fn,
        areaalasc_fn = run_prijstool_preprocessing_areaalasc_fn
    params:
        scenario = scenario,
        calc = calc,
        d = data_options
    output:
        cropdata_fn = run_prijstool_preprocessing_cropdata_fn,
        cropdata_split_fn = run_prijstool_preprocessing_cropdata_split_fn
    script:
        run_prijstool_preprocessing_script

rule run_prijstool:
    input:
        script_fn = "src/processing/prijstool/model.py",
        elasticity_fn = run_prijstool_elasticity_fn,
        crop_prices_fn = run_prijstool_crop_prices_fn,
        cropdata_split_sce_fn = run_prijstool_preprocessing_cropdata_split_fn,
        cropdata_split_ref_fn = run_prijstool_cropdata_split_ref_fn
    params:
        calc = calc
    output:
        outnam1_fn = run_prijstool_outnam1_fn,
        twpaynam_fn = run_prijstool_twpaynam_fn,
        twpcyfil_fn = run_prijstool_twpcyfil_fn,
        twpcafil_fn = run_prijstool_twpcafil_fn
    script:
        run_prijstool_script

rule bereken_droogterisico:
    input:
        elasticity_fn = run_prijstool_elasticity_fn,
        crop_prices_fn = run_prijstool_crop_prices_fn,
        cropdata_split_sce_fn = run_prijstool_preprocessing_cropdata_split_fn,
        cropdata_split_ref_fn = run_prijstool_cropdata_split_ref_fn,
        sce_output_fn = run_prijstool_outnam1_fn,
    output:
        droogterisico_fn = droogterisico_fn,
    params:
        calc = calc
    script:
        uitsplitsing_welvaart_script

rule risico_hoofdregio:
    input:
        subregio_fn = risico_subregio_fn,
        hoofdregio_fn = risico_hoofdregio_fn,
        droogterisico_fn = droogterisico_fn
    params:
        scenario=scenario
    output:
        droogterisico_hoofdregios_fn = risico_hoofdregio_droogterisico_hoofdregios_fn
    script:
        risico_hoofdregio_script
