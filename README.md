# HadGEM3-GC5-EERIE-decription-paper
This repo contains the data and figure code for the Roberts et al. manuscript: "Description of a hierarchy of global coupled climate models including eddy-rich resolution using CMIP6-based simulation design" to be submitted to Geoscientific Model Development.

Each of the figures in the manuscript has a directory in this repo, and code and data which can reproduce the figures. However, the python codes use a variety of packages but the environment is not included here. All of the packages are well known and available online.

The Met Office use "workflow names" when we run models on our supercomputer. Hence many of the data files found in this repo use those names, rather than the GC5E-LL, historical/piControl etc used in the manuscript. The table below gives the translation between workflow name and resolution/experiment to make this clearer.
| Experiment name | workflow name | 
| ----- | ----- |
| GC5E-LL |
| piSpinup | u-cw701  | 
| piControl | u-cy163  | 
| historical | u-da156  | 
| ssp245 | u-dc015  | 
| GC5E-MM |
| piSpinup | u-cq538, u-cu582  | 
| piControl | u-cy021  | 
| historical | u-dc396  | 
| ssp245 | u-dg002  | 
| GC5E-HH |
| piSpinup | u-cq525, u-cv839, u-cw136  | 
| piControl | u-cx993  | 
| historical | u-di356  | 
| ssp245 | u-dq389  | 
