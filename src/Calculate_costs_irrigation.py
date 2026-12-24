# -*- coding: utf-8 -*-
"""
Created on Tue Oct 18 13:32:38 2022

@author: america
"""
import pandas as pd
import os
import numpy as np
import datetime
import xarray as xr
import imod

#################################
## IN TE VULLEN DOOR GEBRUIKER ##
#################################
path_basisdata = r"p:\11210039-dpzw-effectmodules\_DATA\Basisdata"
path_data = r"p:\11210039-dpzw-effectmodules\_DATA\postprocessed"
path_output = r"p:\11210039-dpzw-effectmodules\Landbouw\data\2-interim"

scenarios = ['REF2028','S2050','RP2050','DP2050','W2050','S2100','RP2100']#,'REF2028','S2050','RP2050','DP2050','W2050','S2100','RP2100']#,,]
ensembles = ['a','b','c']

years = range(2011,2023)

F_arbeidskosten = 0.5 #Arbeidskosten =0,5 €/mm/ha (0,5 uur arbeid per ha per gift ; 1 uur kost € 25; 25 mm per gift)
F_energiekosten = 1.56 #Energiekosten= 1,56 €/mm/ha (10 liter diesel per uur; 3 uur per ha; € 1,3 /liter; 25 mm per gift)

# %% Functie
def grid_vergroten(da,voorbeeldextent):
    """ Na het inladen van .p00x grids met imod-python is het extent van sommige grids te klein,
    omdat deze variabele niet bestaat in een deel van de pks gebieden. Hiervoor wordt
    gecorrigeerd"""
    ## Replace grid to nan
    voorbeeldextent_nan = xr.full_like(voorbeeldextent,np.nan)
    ## Vergroot het extent van de data-array
    da_extent_nan = voorbeeldextent_nan.combine_first(da)
    ## Vervang de nans naar 0
    da_extent = da_extent_nan.fillna(0)
    return(da_extent_nan) 
#%%##############################
##### MAKE EVERYTHING READY #####
#################################
## Per modelrun de folders maken

for s in scenarios:
    for ens in ensembles:
        dirs = [
                rf"{path_output}/2-interim/{s}",
                rf"{path_output}/2-interim/{s}/{s}{ens}"
            ]
        
        for dr in dirs:
            if not os.path.exists(dr):
                os.makedirs(dr)
        
        
        #%%##############################
        ##### BEREKEN KOSTEN BEREGENING #####
        #################################
        voorbeeld_ex = imod.rasterio.open(rf'p:\11210039-dpzw-effectmodules\_DATA\Basisdata\REF\LGN250.asc')
        
        # select landuse map
        if 'REF' in s:
            path_areaal = rf"{path_basisdata}\REF\UOPP.asc"
            startjaar = 1991
            eindjaar = 2020
        if 'RP' in s:
            path_areaal = rf"{path_basisdata}\RP\UOPP.asc"
            startjaar = 2026
            eindjaar = 2055
        if 'DP' in s:
            path_areaal = rf"{path_basisdata}\DP\UOPP.asc"
            startjaar = 2026
            eindjaar = 2055
        if 'S' in s:
            path_areaal = rf"{path_basisdata}\S\UOPP.asc"
            if '2100' in s:
                startjaar = 2073
                eindjaar = 2102
            else:
                startjaar = 2034
                eindjaar = 2063
        if 'W' in s:
            path_areaal = rf"{path_basisdata}\W\UOPP.asc"
            startjaar = 2034
            eindjaar = 2063
        
        aantal_jaar = eindjaar-startjaar+1
        
        for year in range(startjaar,eindjaar +1):
            pssw = xr.open_dataset(path_data + rf'/{s}/{s}{ens}/Metaswap/bdgPssw.nc')["bdgpssw"].sel(time=slice(f'01-01-{year}',f'31-12-{year}'))
            psgw = xr.open_dataset(path_data + rf'/{s}/{s}{ens}/Metaswap/bdgPsgw.nc')["bdgpsgw"].sel(time=slice(f'01-01-{year}',f'31-12-{year}'))
            F_areaal = imod.rasterio.open(path_areaal)
            
            pssw_year_m = pssw.sum(dim='time')
            psgw_year_m = psgw.sum(dim='time')
            
            beregening_m = pssw_year_m + psgw_year_m
            beregening_mm = beregening_m * 1000
            beregening_mm = grid_vergroten(beregening_mm,voorbeeld_ex)
            
            imod.rasterio.save(rf'{path_output}/{s}/{s}{ens}/beregening_mm_{year}.asc',beregening_mm.squeeze('layer').drop('layer'),nodata=-9999)
            
            arbeidskosten = beregening_mm * F_arbeidskosten * (F_areaal / 10000) #omzetten m2 naar ha
            energiekosten = beregening_mm * F_energiekosten * (F_areaal / 10000) 
            arbeidskosten = grid_vergroten(arbeidskosten,voorbeeld_ex)
            energiekosten = grid_vergroten(energiekosten,voorbeeld_ex)
            
            imod.rasterio.save(rf'{path_output}/{s}/{s}{ens}/arbeidskosten_{year}.asc',arbeidskosten.squeeze('layer').drop('layer'),nodata=-9999)
            imod.rasterio.save(rf'{path_output}/{s}/{s}{ens}/energiekosten_{year}.asc',energiekosten.squeeze('layer').drop('layer'),nodata=-9999)
            
