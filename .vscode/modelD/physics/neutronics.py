from data import datamodels, plasmaprofiles
from physics import confinement, fusionpower, plasmageometry, radiation, stability


def calc_neutron_wall_load(neutron_power: float, wall_area: float) -> float: #W/m^2
    neutron_wall_load = neutron_power / wall_area
    return neutron_wall_load


