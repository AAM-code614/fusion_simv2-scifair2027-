from data import datamodels, plasmaprofiles
from physics import confinement, fusionpower, plasmageometry, radiation, stability


def calc_neutron_wall_load(dataG: datamodels.PlasmaGeometry, dataF: datamodels.FusionParameters) -> float: #W/m^2
    neutron_power = fusionpower.calc_neutron_power(dataF, dataG)
    wall_area = plasmageometry.calc_plasma_surface_area(dataG)
    neutron_wall_load = neutron_power/wall_area
    return neutron_wall_load


