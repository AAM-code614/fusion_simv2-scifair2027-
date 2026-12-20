import numpy as np
from data.datamodels import ReactorResults


MAX_GREENWALD_FRACTION = 1.0
MAX_NORMALIZED_BETA = 3.0
MIN_Q95 = 3.0
MAX_NEUTRON_WALL_LOADING = 2e6  # W/m^2
MAX_ION_TEMPERATURE = 40.0     # keV
MAX_ELECTRON_TEMPERATURE = 40.0 # keV

def calc_constraint_residuals(results: ReactorResults, min_net_electric_power: float):

    return np.array([
        1 - results.greenwald_fraction / MAX_GREENWALD_FRACTION,

        1 - results.normalized_beta / MAX_NORMALIZED_BETA,

        results.q95 / MIN_Q95 - 1,

        1 - results.neutron_wall_loading / MAX_NEUTRON_WALL_LOADING,

        1 - results.central_ion_temperature / MAX_ION_TEMPERATURE,

        1 - results.central_electron_temperature / MAX_ELECTRON_TEMPERATURE,

        results.auxiliary_heating_power / 1e6,

        (results.net_electric_power - min_net_electric_power) / 1e6
    ])