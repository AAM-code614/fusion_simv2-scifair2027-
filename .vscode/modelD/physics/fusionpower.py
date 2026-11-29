from data import datamodels, plasmaprofiles
from fusion_neutron_utils import reactivity
from physics.plasmageometry import calc_plasma_volume
from physics import confinement
import numpy as np
import scipy as sp




def calc_fusion_power(dataF: datamodels.FusionParameters, dataV: datamodels.PlasmaGeometry) -> float:

    """
    Calculate the fusion power based on the given parameters.
    
    Parameters:
    ion_density (float): The ion density of the plasma (in m^-3).
    plasma_temperature (float): The plasma temperature (in keV).
    energy_per_reaction (float): The energy released per fusion reaction (in MeV).
    reactivity (float): The reactivity of the fusion reaction (in m^3/s).
    
    Returns:
    float: The calculated fusion power (in Watts).

    """

    reactivity_value = reactivity(
    ion_temperature=dataF.ion_temperature,
    temperature_units="keV",
    reactivity_units="m^3/s",
    reaction="D+T=n+a",
    equation="Bosch-Hale"
)

    plasma_volume = calc_plasma_volume(dataV)
    energy_per_reaction_joules = dataF.energy_per_reaction * 1.602176634e-13
    fusion_power = dataF.ion_density**2 * 0.25 * reactivity_value * energy_per_reaction_joules * plasma_volume
    return fusion_power

def calc_fusion_power_density(dataF: datamodels.FusionParameters) -> float:
    energy_per_reaction_joules = dataF.energy_per_reaction * 1.602176634e-13
    reactivity_value = reactivity(
        ion_temperature=dataF.ion_temperature,
        temperature_units="keV",
        reactivity_units="m^3/s",
        reaction="D+T=n+a",
        equation="Bosch-Hale"
    )
    fusion_reaction_rate_density = dataF.deuterium_density*dataF.tritium_density*reactivity_value
    fusion_power_density = fusion_reaction_rate_density * energy_per_reaction_joules
    return fusion_power_density


def calc_radial_fusion_power_density(dataF: datamodels.FusionParameters) -> np.ndarray:

    ion_temperature = plasmaprofiles.profiles["T_i_keV"].to_numpy()
    deuterium_density = plasmaprofiles.profiles["n_D_m3"].to_numpy()
    tritium_density = plasmaprofiles.profiles["n_T_m3"].to_numpy()
    helium_density = plasmaprofiles.profiles["n_He_m3"].to_numpy()
    neon_density = plasmaprofiles.profiles["n_Ne_m3"].to_numpy()
    tungsten_density = plasmaprofiles.profiles["n_W_m3"].to_numpy()

    power_densities = []

    for T_i, n_D, n_T, n_He, n_Ne, n_W in zip(ion_temperature, deuterium_density, tritium_density, helium_density, neon_density, tungsten_density):

        fusion_params_at_rho = datamodels.FusionParameters(
            deuterium_density=n_D,
            tritium_density=n_T,
            helium_density=n_He,
            neon_density=n_Ne,
            tungsten_density=n_W,
            ion_temperature=T_i,
            electron_temperature=dataF.electron_temperature,
            energy_per_reaction=dataF.energy_per_reaction
        )
        calculated_fusion_power_density = calc_fusion_power_density(fusion_params_at_rho)
        power_densities.append(calculated_fusion_power_density)

    return np.array(power_densities)

def calc_total_fusion_power(dataF: datamodels.FusionParameters, dataV: datamodels.PlasmaGeometry) -> float:  #WATTS
    radial_power_density = calc_radial_fusion_power_density(dataF)
    total_fusion_power = plasmaprofiles.volume_avg(radial_power_density, plasmaprofiles.rho) * calc_plasma_volume(dataV)
    return total_fusion_power


def calc_neutron_power(dataF: datamodels.FusionParameters, dataV: datamodels.PlasmaGeometry) -> float:  #WATTS
    neutron_power = calc_total_fusion_power(dataF, dataV) * (14.1/17.6)
    return neutron_power

def calc_alpha_power(dataF: datamodels.FusionParameters, dataV: datamodels.PlasmaGeometry) -> float:  #WATTS
    alpha_power = calc_total_fusion_power(dataF, dataV) * (3.5/17.6)
    return alpha_power

def alpha_heating_power(dataF: datamodels.FusionParameters, dataV: datamodels.PlasmaGeometry) -> float:  #WATTS
    deposition_fraction = 1.0
    alpha_heating_power = calc_alpha_power(dataF, dataV) * deposition_fraction
    return alpha_heating_power

def external_heating_power(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters) -> float: #WATTS
    ext_heating_power = (confinement.calc_plasma_loss_power(dataF, dataG, dataM, dataC)*1e6) - alpha_heating_power(dataF, dataG)
    return ext_heating_power

def calc_fusion_gain(dataF: datamodels.FusionParameters, dataG: datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC: datamodels.ConfinementParameters) -> float:
    fusion_gain = (calc_total_fusion_power(dataF, dataG)) / (external_heating_power(dataF, dataG, dataM, dataC))
    return fusion_gain

def ignition_margin(dataF: datamodels.FusionParameters, dataG:datamodels.PlasmaGeometry, dataM: datamodels.MagneticFieldParameters, dataC:datamodels.ConfinementParameters) -> float:
    ignition_margin = (alpha_heating_power(dataF, dataG)) / (confinement.calc_plasma_loss_power(dataF, dataG, dataM, dataC)*1e6)
    return ignition_margin
