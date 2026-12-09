'''
NAME:
    plot_toa

DESCRIPTION:
    Plot timeseries of the toa, and outgoing SW, LW components

USAGE: 
    Execute as a script from command line

AUTHOR:
    Malcolm Roberts

LAST MODIFIED:
    09-12-2026

'''

import iris.coord_categorisation as icc
import os, subprocess, glob
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import iris
import iris.analysis
import iris.plot as iplt
from scipy.stats import norm
from matplotlib.patches import Circle, Wedge, Polygon
from matplotlib.collections import PatchCollection
from matplotlib.ticker import (MultipleLocator, AutoMinorLocator)

# need to run from the output directory
# assumes that years in file names are real years

datadir = './'

colourname = ['red','pink','magenta','blue','green','orange','aqua','lime','sienna','black']
colour = ['blue', 'red', 'green']
colours=[0.3,0.5,0.8,0.4,0.4] # red, blue and green shades]

stash_toa = {'swin': 'm01s01i207', 'swout':'m01s01i208', 'lwout':'m01s03i332', 'ts': 'm01s00i024', 'pr': 'm01s05i216', 'tas': 'm01s03i236'}
stash_units = {'toa': ['TOA net radiation (W/m2)', 'W/m2'], 'pr': ['Total precipitation (60S-60N) (mm/day)', 'mm/day'], 'ts': ['Surface temperature (K)', 'K'], 'tas': ['Surface air temperature (K)', 'K'], 'cld': ['Total cloud cover (%)', '%'], 'swout': ['Outgoing SW radiation (W/m2)', 'W/m2'], 'lwout': ['Outgoing LW radiation (W/m2)', 'W/m2']}
stash_range = {'toa': [-1.5,2.5], 'tas': [285., 288.], 'ts': [287.5, 289.5], 'pr':[3.2, 3.5], 'cld': [0.68, 0.73]}
stash_st = {'st': 'm01s00i024'}
stash_st = {'st': 'm01s00i024', 'sat':'m01s03i236'}

lat_range = [-60., 60.]
lon_range = [0., 360.]

year_constraint_1850_2050 = iris.Constraint(coord_values = {'year' : lambda l : 1850 <= l <= 2050})
year_constraint_1850_2090 = iris.Constraint(coord_values = {'year' : lambda l : 1850 <= l <= 2090})
year_constraint_2001_2014 = iris.Constraint(coord_values = {'year' : lambda l : 2001 <= l <= 2014})

max_min = {}
max_min['toa'] = [-1.5, 1.5]
max_min['swout'] = [96, 107]
max_min['lwout'] = [235, 247]

def read_ceres_ebaf():
    obs_vars = {}
    obs_ts = {}
    obs_vars['toa'] = 'toa_net_downward_radiative_flux'
    obs_vars['swout'] = 'toa_outgoing_shortwave_flux'
    obs_vars['lwout'] = 'toa_outgoing_longwave_flux'
    for var in obs_vars:
        c = iris.load_cube('./data/CERES_EBAF_Ed4.2_2000-2022_'+var+'.nc')
        obs_ts[var] = c
    return obs_ts
    
def coordRange(c_max, c_min, colors):
    coordlist = []
    patches = []
#    array_max = datain.max(axis=model_index)[:]
#    array_min = datain.min(axis=model_index)[:]
    years = c_max.coord('year').points
    for i,u in zip(years, c_max.data):
        coordlist.append([i,u])

    for i,l in zip(years[::-1], c_min.data[::-1]):
        coordlist.append([i,l])

    poly1 = Polygon(np.array(coordlist), True)
    patches.append(poly1)
    p = PatchCollection(patches, cmap=mpl.cm.jet, alpha=.2)
    p.set_clim(0.,1.)

# colors needs to be an array
#    p.set_array(np.array(colors[imod:imod+1]))
    p.set_array(np.array([colors[0],colors[1]]))
    
    return p

def plot_fields(runs, ts, obs_ts, var=['toa']):
    data = {}
    cumsum = {}
    runids = []
    for ifl, fld in enumerate(var):
        fig = plt.figure(figsize=(14,6),dpi=100)#dpi=300
        ax=fig.add_subplot(1,1,1)
        for ir, run in enumerate(runs):
            if fld == 'toa':
                ax=fig.add_subplot(3,1,ir+1)
            model_runid = run['control']['runid'].copy()
            model_runid.extend(run['hist']['runid'])
            print('model_runid ',model_runid)
            for imod, runid in enumerate(model_runid):
                resol = run['resol']
                cube = ts[runid][fld]
                #iris.save(cube, './'+runid+'_'+resol+'_'+fld+'.nc', unlimited_dimensions = ['time'])
                mean = cube.collapsed('time', iris.analysis.MEAN)
                #print('mean ',mean.data)
                mean_str = str(round(float(mean.data),2))
                label = run['resol']
                offset = 0; offyear = 0
                data[runid] = cube.data
                years = cube.coord('year').points
                print('years ',runid, years, run['control']['runid'])
                #years -= 1850
                if 'spinup' in run:
                    if runid in run['spinup']['runid']:
                        #years += 240
                        years -= 440
                if runid in run['control']['runid']:
                    #years += 240
                    years -= 200
                print('var ',fld, runid, mean_str, years)
                #runids.append(runid)

                clev_ens = plt.plot(years, data[runid], linestyle = '-', label = label+'('+mean_str+')', \
                                    linewidth = 2, alpha=0.8, color=colour[ir])

                cumsum[runid] = np.cumsum(data[runid])
            mean = obs_ts[fld].collapsed('time', iris.analysis.MEAN)
            #print('mean ',mean.data)
            mean_str = str(round(float(mean.data),2))
            if fld == 'toa' or ir == 2:
                plt.plot(obs_ts[fld].coord('year').points, obs_ts[fld].data, color='black', linewidth=2, label='CERES-EBAF'+'('+mean_str+')')
            else:
                plt.plot(obs_ts[fld].coord('year').points, obs_ts[fld].data, color='black', linewidth=2)

            #ax.get_xaxis().get_major_formatter().set_useOffset(False)
            #ax.get_yaxis().get_major_formatter().set_useOffset(False)
            plt.plot([1850, 1850],max_min[fld], linestyle='--', color='black')
            #plt.plot([0, 440],[0, 0], linestyle='--', color='black')
            plt.plot([1650, 1650],max_min[fld], linestyle='--', color='black')
            plt.plot([2014, 2014],max_min[fld], linestyle='--', color='black')
            
            #plt.plot([1650, 2100],[0, 0], linestyle='--', color='black')
            if fld == 'toa':
                plt.plot([1650, 2014],[0, 0], linestyle='--', color='black')
            #plt.plot([1400, 2100],[0, 0], linestyle='--', color='black')
            plt.legend(loc='upper left', fontsize='small', ncol=2)
            plt.ylabel(stash_units[fld][1])
            if ir == 0:
                plt.title(stash_units[fld][0])
            plt.xlabel('Year')
            #plt.ylim([stash_range[fld][0], stash_range[fld][1]])
            plt.ylim(max_min[fld])
        fig.subplots_adjust(bottom=0.1, left=0.1, right=.95, top=.95, wspace=0.2, 
                        hspace=0.27)
        plt.savefig('./EERIE_'+fld+'.png')
        plt.show()
    return cumsum

def number_to_year(x):
    return x +1850-240-200

def year_to_number(x):
    return x -1850+240+200
    
def plot_fields_toa(runs, ts, obs_ts, var=['toa']):
    expts = ['spinup', 'control', 'hist']
    data = {}
    cumsum = {}
    runids = []
    for ifl, fld in enumerate(var):
        fig = plt.figure(figsize=(14,6),dpi=100)#dpi=300
        gs_axes = fig.add_gridspec(3, 1, height_ratios=[1, 1, 1])
        fontsize = 10
        axis_font = {'fontname':'Arial', 'size':'10'}
        plt.rcParams.update({'font.size': 10})
        if fld != 'toa':
            fontsize = 14
            plt.rcParams.update({'font.size': fontsize})
            plt.rc('axes', titlesize=fontsize)
            plt.rc('axes', labelsize=fontsize)
            plt.rc('xtick', labelsize=fontsize)
            plt.rc('ytick', labelsize=fontsize)
            axis_font = {'fontname':'Arial', 'size':str(fontsize)}
            ax=fig.add_subplot(1,1,1)

        for ir, run in enumerate(runs):
            if fld == 'toa':
                ax = fig.add_subplot(gs_axes[ir,0])

            model_runid = run['control']['runid'].copy()
            model_runid.extend(run['hist']['runid'])
            print('model_runid ',model_runid)
            for ie, expt in enumerate(expts):
                runids = run[expt]['runid']
                cubel = []
                years = []
                for runid in runids:
                    cubel.extend(ts[runid][fld].data)
                    years.extend(ts[runid][fld].coord('year').points)
                years = np.asarray(years, dtype=np.float32)
                print('cubel ',run, expt, cubel)
                print('mean ',np.mean(cubel))
                print('years ',years, runids, runids[0])
                for runid in [runids[0]]:
                    resol = run['resol']
                    data[runid] = cubel
                    mean = np.mean(cubel)
                    #print('mean ',mean.data)
                    mean_str = str(round(float(mean),2))
                    label = run['resol']+'_'+expt+' '
                    offset = 0; offyear = 0
                    #data[runid] = cube.data
                    #years -= 1850
                    if expt == 'spinup':
                        yoffset = -1850
                    elif expt == 'control':
                        yoffset = -1850+240
                    elif expt == 'hist':
                        yoffset = -1850+240+200
                    else:
                        yoffset = -1850+240+200
                    #runids.append(runid)
                    #years = cube.coord('year').points.copy()
                    years_orig = years.copy()
                    data_dummy = np.zeros(len(years_orig))
                    years += yoffset
                    print('years ',runid, years, run['control']['runid'])
                    #stop
                    label1 = label+'('+mean_str+')'
                    clev_ens = ax.plot(years, data[runid], linestyle = '-', label = label1, \
                                    linewidth = 2, alpha=0.8, color=colour[ir])
                    cumsum[(runid, fld)] = np.cumsum(data[runid])
                    data[(runid, fld)] = data[runid]
                    print('runid ',runid, years)

            if ir < 2 and fld == 'toa':
                #ax.axes.get_xaxis().set_visible(False)
                plt.xticks(color='w')
            if expt == 'hist':
                mean = obs_ts[fld].collapsed('time', iris.analysis.MEAN)
                #print('mean ',mean.data)
                mean_str = str(round(float(mean.data),2))
                year_obs = obs_ts[fld].coord('year').points.copy()
                year_obs += -1850 + 200 + 240
                if fld == 'toa' or ir == 2:
                    ax.plot(year_obs, obs_ts[fld].data, color='black', linewidth=2, label='CERES-EBAF'+'('+mean_str+')')
                else:
                    ax.plot(year_obs, obs_ts[fld].data, color='black', linewidth=2)
            # add a real year axis
            if ir == 0:
                secax_x2 = ax.secondary_xaxis('top', functions=(number_to_year, year_to_number))
                secax_x2.set_xlabel('Calendar year (historical onwards)')
                
            ax.xaxis.set_minor_locator(MultipleLocator(50))
            ax.yaxis.set_minor_locator(MultipleLocator(0.5))
            plt.plot([240, 240],max_min[fld], linestyle='--', color='black')
            plt.plot([440, 440],max_min[fld], linestyle='--', color='black')
            
            if fld == 'toa':
                plt.plot([0, 610],[0, 0], linestyle='--', color='black')
            plt.legend(loc='upper left', fontsize=fontsize, ncol=4)
            if fld == 'toa':
                if ir == 0:
                    plt.title(stash_units[fld][0], loc='left')
                if ir == 1:
                    plt.ylabel(stash_units[fld][0], **axis_font)
            else:
                plt.title(stash_units[fld][0], loc='left')
                plt.ylabel(stash_units[fld][0], **axis_font)
            plt.xlabel('Relative year', **axis_font)
            plt.xlim([0, 610])
            #plt.ylim([stash_range[fld][0], stash_range[fld][1]])
            plt.ylim(max_min[fld])
        fig.subplots_adjust(bottom=0.1, left=0.1, right=.95, top=.87, wspace=0.2, 
                            hspace=0.05)
        plt.savefig('./plots/eerie_'+fld+'.png', bbox_inches='tight', pad_inches=0.1)
        plt.show()
    return cumsum, data

def check_dates(cube_c, cube_h, min_length):
    try:
        icc.add_year(cube_c, 'time', name = 'year')
    except:
        pass
    try:
        icc.add_year(cube_h, 'time', name = 'year')
    except:
        pass
    for iy in range(min_length):
        if cube_c.coord('year').points[iy] != cube_h.coord('year').points[iy]:
            print('year coords do not agree')
            print('cube_c years ',cube_c.coord('year').points)
            print('cube_h years ',cube_h.coord('year').points)
            print(iy, cube_c.coord('year').points[iy], cube_h.coord('year').points[iy])
            raise Exception('non-agreement in year coords')

if __name__ == '__main__':
    
    n96 = {}; n216 = {}; n640 = {}
    n96['resol'] = 'LL'
    n96['spinup'] = {'runid': ['u-cw701'], 'c': 'blue'}
    n96['control'] = {'runid': ['u-cy163'], 'c': 'blue', 'end_year': [1851, 2050]}
    n96['hist'] = {'runid': ['u-da156'], 'c': 'blue', 'end_year': [1851, 2015]}
    n96['ssp245'] = {'runid': ['u-dc015'], 'c': 'blue', 'end_year': [2015, 2100]}
    
    n216['resol'] = 'MM'
    n216['spinup'] = {'runid': ['u-cq538', 'u-cu582'], 'c': 'red', 'end_year': [1851, 2020, 2090]}
    n216['control'] = {'runid': ['u-cy021'], 'c': 'red', 'end_year': [1850, 2050]}
    n216['hist'] = {'runid': ['u-dc396'], 'c': 'red', 'end_year': [1850, 2015]}
    n216['ssp245'] = {'runid': ['u-dg002'], 'c': 'ref', 'end_year': [2015, 2100]}
    
    n640['resol'] = 'HH'
    n640['spinup'] = {'runid': ['u-cq525', 'u-cv839', 'u-cw136'], 'c': 'green', 'end_year': [1851, 2043, 2053, 2090]}
    n640['control'] = {'runid': ['u-cx993'], 'c': 'green', 'end_year': [1850, 2050]}
    n640['hist'] = {'runid': ['u-di356'], 'c': 'green', 'end_year': [1850, 2015]}
    n640['ssp245'] = {'runid': ['u-dq389'], 'c': 'green', 'end_year': [2015, 2100]}

    runs = [n96, n216, n640]

    fields = {'c99s00i002_Global':['Global TOA', 'W/m2']}
    fields = stash_toa
    c_diff = {}
    
    ts = {}
    var_names = ['toa', 'swout', 'lwout']
    for run in runs:
        print('run ',run)
        spinup_runid = run['spinup']['runid']
        for runid in spinup_runid:
            ts[runid] = {}
            for var in var_names:
                fout = datadir+'/data/toa_spinup_'+runid+'_'+var+'.nc'
                c = iris.load_cube(fout)
                c1 = c.extract(year_constraint_1850_2090)
                ts[runid][var] = c1

        control_runid = run['control']['runid']
        for runid in control_runid:
            ts[runid] = {}
            for var in var_names:
                fout = datadir+'/data/toa_picontrol_'+runid+'_'+var+'.nc'
                c = iris.load_cube(fout)
                c1 = c.extract(year_constraint_1850_2050)
                ts[runid][var] = c1

        hist_runid = run['hist']['runid']
        for runid in hist_runid:
            ts[runid] = {}
            for var in var_names:
                fout = datadir+'/data/toa_historical_'+runid+'_'+var+'.nc'
                c = iris.load_cube(fout)
                ts[runid][var] = c

    obs_ts = read_ceres_ebaf()
    cumsum, data = plot_fields_toa(runs, ts, obs_ts, var=var_names)
    
