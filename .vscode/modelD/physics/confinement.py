from data import datamodels, plasmaprofiles
import physics
import numpy as np

def calc_line_electron_density(dataF: datamodels.FusionParameters) -> float:
    
    electron_density = dataF.deuterium_density + dataF.tritium_density + 2 * dataF.helium_density + 10 * dataF.neon_density + 74 * dataF.tungsten_density

    line_electron_density = plasmaprofiles.line_avg(electron_density, plasmaprofiles.rho)
    return line_electron_density


def calc_greenwald_limit(dataM: datamodels.MagneticFieldParameters, dataG: datamodels.PlasmaGeometry) -> float:
    
    I_p = dataM.plasma_current  # Plasma current in MA
    a = dataG.minor_radius      # Minor radius in meters
    n_G = I_p / (np.pi * a**2)  # Greenwald limit in 10^20 m^-3
    return n_G * 1e20  # Convert to m^-3

def calc_greenwald_fraction(line_electron_density: float, greenwald_limit: float) -> float:
    
    return line_electron_density / greenwald_limit  # Fraction of Greenwald limit



def calc_confinement_coefficient(dataM: datamodels.MagneticFieldParameters, dataG: datamodels.PlasmaGeometry, dataC: datamodels.ConfinementParameters, line_electron_density: float) -> float:
    confinement_coefficient = 0.0562 * (dataC.confinement_enhancement_factor) * (dataM.plasma_current**0.93) * (dataM.magnetic_field_strength ** 0.15) * ((line_electron_density/1e19) ** 0.41) * (dataG.major_radius ** 1.97) * (dataG.elongation ** 0.78) * (dataC.mean_ion_mass ** 0.19) * ((dataG.minor_radius/dataG.major_radius) ** 0.58)
    return confinement_coefficient

def calc_plasma_loss_power(stored_energy: float, confinement_coefficient: float) -> float:  #WATTS

    stored_energy_MJ = stored_energy / 1e6
    loss_power = (stored_energy_MJ / confinement_coefficient) ** (1/0.31)
    return loss_power * 1e6  # Convert back to Watts

def calc_confinement_time(confinement_coefficient: float, loss_power: float) -> float:
    loss_power_MW = loss_power / 1e6  # Convert loss power to MW

    confinement_time = confinement_coefficient * (loss_power_MW ** -0.69)
    return confinement_time

