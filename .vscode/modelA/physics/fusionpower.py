from data import datamodels
from fusion_neutron_utils import reactivity
from physics.plasmageometry import calc_plasma_volume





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
    ion_temperature=dataF.plasma_temperature,
    temperature_units="keV",
    reactivity_units="m^3/s",
    reaction="D+T=n+a",
    equation="Bosch-Hale"
)

    plasma_volume = calc_plasma_volume(dataV)
    energy_per_reaction_joules = dataF.energy_per_reaction * 1.602176634e-13
    fusion_power = dataF.ion_density**2 * 0.25 * reactivity_value * energy_per_reaction_joules * plasma_volume
    return fusion_power
